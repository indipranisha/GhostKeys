package dev.ghostkeys.receiver
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class BatchJobsTest {
 private fun options()=JSONObject().put("wpm",800).put("frequency",0).put("pause_min",0).put("pause_max",0).put("random_pauses",false).put("mistakes",false).put("mistake_rate",0)
 @Test fun exact128CharactersAndDuplicateRejection() {
  val lock=Any();var output="";val jobs=BatchJobs(lock,{require(it=="session")},{char,_,_->synchronized(lock){output+=char}},{JSONObject()})
  fun submit(index:Int)=synchronized(lock){jobs.submit(JSONObject().put("session","session").put("index",index).put("text","x".repeat(128)).put("options",options()).put("final",true))}
  val job=submit(0);val deadline=System.nanoTime()+3_000_000_000
  var result:JSONObject
  do {Thread.sleep(10);result=synchronized(lock){jobs.snapshot("session",job.getString("id"))}}while(result.getString("state")=="running" && System.nanoTime()<deadline)
  assertEquals("done",result.getString("state"));assertEquals("x".repeat(128),output);assertEquals(128,result.getInt("applied"))
  try{submit(0);fail("Duplicate accepted")}catch(_:IllegalArgumentException){}
 }
 @Test fun humaniseCorrectionAndLongPauseCanBeCancelled() {
  val lock=Any();var output="";var corrections=0
  val jobs=BatchJobs(lock,{}, {char,wrong,_->synchronized(lock){output+=char;if(wrong!=null)corrections++}},{JSONObject()})
  val opts=options().put("frequency",1).put("pause_min",30000).put("pause_max",30000).put("random_pauses",true).put("mistakes",true).put("mistake_rate",100)
  val job=synchronized(lock){jobs.submit(JSONObject().put("session","s").put("index",0).put("text","abc").put("options",opts).put("final",true))}
  val end=System.nanoTime()+1_000_000_000
  while(synchronized(lock){output.isEmpty()} && System.nanoTime()<end)Thread.sleep(5)
  val start=System.nanoTime();synchronized(lock){jobs.cancel()};assertTrue(System.nanoTime()-start<100_000_000)
  Thread.sleep(50);assertEquals("a",output);assertEquals(1,corrections)
  assertEquals("cancelled",synchronized(lock){jobs.snapshot("s",job.getString("id"))}.getString("state"))
 }
 @Test fun invalidOptionsAndOversizedTextRejectedBeforeInput() {
  val jobs=BatchJobs(Any(),{},{_,_,_->fail("Unexpected input")},{JSONObject()})
  for(n in listOf(0,129))try{jobs.submit(JSONObject().put("session","s").put("index",0).put("text","a".repeat(n)).put("options",options()).put("final",true));fail()}catch(_:IllegalArgumentException){}
  try{BatchOptions.parse(options().put("wpm",801));fail()}catch(_:IllegalArgumentException){}
  try{BatchOptions.parse(options().put("frequency",true));fail()}catch(_:IllegalArgumentException){}
 }
 @Test fun pauseResumePreservesProgress() {
  val lock=Any();var output="";val jobs=BatchJobs(lock,{}, {c,_,_->synchronized(lock){output+=c}},{JSONObject()})
  val job=synchronized(lock){jobs.submit(JSONObject().put("session","s").put("index",0).put("text","abc").put("options",options().put("wpm",100)).put("final",true));}
  Thread.sleep(30);synchronized(lock){jobs.control("s",true)};val prefix=synchronized(lock){output};Thread.sleep(180);assertEquals(prefix,output)
  synchronized(lock){jobs.control("s",false)};Thread.sleep(450)
  assertEquals("abc",output);assertEquals("done",synchronized(lock){jobs.snapshot("s",job.getString("id"))}.getString("state"))
 }
}
