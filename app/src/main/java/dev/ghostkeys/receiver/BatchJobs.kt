package dev.ghostkeys.receiver

import org.json.JSONObject
import java.util.UUID
import kotlin.concurrent.thread
import kotlin.random.Random

internal data class BatchOptions(val wpm:Double,val frequency:Int,val low:Int,val high:Int,val random:Boolean,val mistakes:Boolean,val rate:Int) {
    companion object {
        fun parse(j:JSONObject):BatchOptions {
            require(j.keys().asSequence().toSet()==setOf("wpm","frequency","pause_min","pause_max","random_pauses","mistakes","mistake_rate")) { "Invalid timing options" }
            fun integer(k:String,range:IntRange):Int { val v=j.get(k);require(v is Int || v is Long);val n=(v as Number).toLong();require(n in range.first.toLong()..range.last.toLong());return n.toInt() }
            val raw=j.get("wpm");require(raw is Number);val wpm=raw.toDouble();require(wpm.isFinite() && wpm in 1.0..800.0)
            require(j.get("random_pauses") is Boolean && j.get("mistakes") is Boolean)
            val low=integer("pause_min",0..30000);val high=integer("pause_max",low..30000)
            return BatchOptions(wpm,integer("frequency",0..10000),low,high,j.getBoolean("random_pauses"),j.getBoolean("mistakes"),integer("mistake_rate",0..100))
        }
    }
}

/** One bounded job, no replay. The input callback runs OUTSIDE lock to keep the IME main thread responsive. */
internal class BatchJobs(private val lock:Any,private val validate:(String)->Unit,
                         private val emit:(String,String?,String)->Unit,private val stats:()->JSONObject) {
    private data class Job(val id:String,val session:String,val index:Int,val chars:List<String>,val final:Boolean,
                           var applied:Int=0,var state:String="running",var error:String?=null)
    private var job:Job?=null
    private var options:BatchOptions?=null
    private var paused=false
    private var cursor=0
    private var nextPause:Int?=null
    private var pauseRandom=Random(System.nanoTime())
    private var mistakeRandom=Random(System.nanoTime())
    val busy:Boolean get()=job?.state=="running"
    fun cancel() { job?.takeIf { it.state=="running" }?.state="cancelled";paused=false }
    fun begin() { cancel();job=null;cursor=0;options=null;nextPause=null;pauseRandom=Random(System.nanoTime());mistakeRandom=Random(System.nanoTime()) }
    private fun interval(o:BatchOptions)=if(o.random)pauseRandom.nextInt(1,o.frequency+1) else o.frequency
    fun submit(data:JSONObject):JSONObject {
        val session=data.getString("session");validate(session)
        val raw=data.get("index");require(raw is Int && raw>=0) { "Invalid cursor" };val index=raw
        val text=data.getString("text");val points=text.codePoints().toArray()
        require(points.size in 1..128 && points.none { it<32 && it!=10 || it==127 || it in 0xD800..0xDFFF }) { "Expected 1–128 supported characters" }
        require(data.get("final") is Boolean);val final=data.getBoolean("final")
        val o=BatchOptions.parse(data.getJSONObject("options"))
        require(index==cursor && (job==null || job?.state=="done")) { "Invalid cursor or unfinished batch; do not replay" }
        require(options==null || options==o) { "Timing cannot change within a session" }
        if(options==null) { options=o;nextPause=if(o.frequency>0)interval(o)else null }
        val current=Job(UUID.randomUUID().toString(),session,index,points.map { String(Character.toChars(it)) },final)
        job=current
        thread(name="ghostkeys-batch",isDaemon=true) { run(current,o) }
        return snapshot(session,current.id)
    }
    fun snapshot(session:String,id:String):JSONObject {
        val j=job;require(j!=null && j.session==session && j.id==id) { "Unknown batch; inspect destination" }
        return JSONObject().put("id",j.id).put("index",j.index).put("applied",j.applied).put("next_index",j.index+j.applied)
            .put("state",j.state).put("complete",j.state=="done").put("paused",paused).put("transfer",stats())
            .also { if(j.error!=null)it.put("error",j.error) }
    }
    fun control(session:String,value:Boolean):JSONObject { validate(session);paused=value;return JSONObject().put("paused",paused) }
    private fun check(j:Job) { check(job===j && j.state=="running") { "Session ended" };validate(j.session) }
    private fun waitFor(j:Job,millis:Double) {
        var left=millis;var previous=System.nanoTime()
        while(true) {
            synchronized(lock) {
                check(j);val now=System.nanoTime()
                if(!paused)left-=(now-previous)/1e6
                previous=now
                if(!paused && left<=0)return
            }
            Thread.sleep(synchronized(lock){if(paused)20L else kotlin.math.ceil(left).toLong().coerceIn(1,20)})
        }
    }
    private fun run(j:Job,o:BatchOptions) {
        try {
            for(char in j.chars) {
                while(true) {
                    waitFor(j,0.0)
                    val plan=synchronized(lock) {
                        check(j)
                        if(paused)null else {
                            val wrong=if(o.mistakes && char.length==1 && char[0] in ('a'..'z')+('A'..'Z') && mistakeRandom.nextInt(100)<o.rate) {
                                (if(char[0].isUpperCase())('A'..'Z')else('a'..'z')).filter { it!=char[0] }.random(mistakeRandom).toString()
                            } else null
                            wrong to System.nanoTime()
                        }
                    } ?: continue
                    emit(char,plan.first,j.session)
                    var delay:Double
                    synchronized(lock) {
                        j.applied++
                        if(job===j)cursor++
                        check(j)
                        delay=(60000.0/(5*o.wpm)-(System.nanoTime()-plan.second)/1e6).coerceAtLeast(0.0)
                        if(nextPause==cursor) { delay+=pauseRandom.nextInt(o.low,o.high+1);nextPause=cursor+interval(o) }
                    }
                    if(!(j.final && j.applied==j.chars.size))waitFor(j,delay)
                    break
                }
            }
            synchronized(lock) { check(j);j.state="done" }
        } catch(e:Exception) { synchronized(lock) { if(j.state!="cancelled")j.state="error";j.error=e.message ?: "Input failed" } }
    }
}
