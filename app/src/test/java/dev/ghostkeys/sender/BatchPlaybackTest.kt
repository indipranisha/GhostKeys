package dev.ghostkeys.sender
import kotlinx.coroutines.runBlocking
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
class BatchPlaybackTest {
 @Test fun unicodeScalarChunksAndHumaniseOptions()=runBlocking {
  val text="a😀  b\nc";val p=Playback(text,Config(countdown=0,batchMode=true,batchSize=2,randomPauses=true,mistakes=true)){}
  var chunk:JSONObject?=null;val output=StringBuilder();var options:JSONObject?=null;var submits=0
  p.runBatch(setOf("humanised_batch_v2"),{path,data->
   if(path=="batch_submit"){chunk=data;submits++;output.append(data.getString("text"));options=data.getJSONObject("options")}
   val d=chunk!!;val n=characterCount(d.getString("text"));JSONObject().put("id",d.getInt("index").toString()).put("index",d.getInt("index")).put("applied",n).put("next_index",d.getInt("index")+n).put("state","done").put("complete",true)
  },{_,_,_->},{},{"session"})
  assertEquals(text,output.toString());assertEquals(text.length,p.cursor);assertEquals(4,submits)
  assertTrue(options!!.getBoolean("random_pauses"));assertTrue(options!!.getBoolean("mistakes"))
 }
 @Test fun uncertainSubmitIsNotRetried()=runBlocking {
  var calls=0;val p=Playback("abc",Config(countdown=0,batchMode=true)){}
  try{p.runBatch(setOf("humanised_batch_v2"),{_,_->calls++;error("lost acknowledgement")},{_,_,_->},{},{"s"});fail()}catch(_:IllegalStateException){}
  assertEquals(1,calls);assertEquals(0,p.cursor)
 }
 @Test fun explicitBatchRequiresNewReceiverAndValidSize()=runBlocking {
  for(size in listOf(1,129))try{Config(batchSize=size).validate();fail()}catch(_:IllegalArgumentException){}
  var began=false;try{Playback("a",Config(countdown=0,batchMode=true)){}.runBatch(emptySet(),{_,_->error("Unexpected")},{_,_,_->},{},{began=true;"s"});fail()}catch(_:IllegalArgumentException){}
  assertFalse(began)
 }
 @Test fun negotiated128AndLegacy64Chunks()=runBlocking {
  for(extended in listOf(false,true)) {
   val sizes=mutableListOf<Int>();val output=StringBuilder();val text="a  b\n"+"x".repeat(125)
   val playback=Playback(text,Config(countdown=0,batchMode=true,batchSize=128)){}
   val features=if(extended)setOf("humanised_batch_v2","batch_128_v1") else setOf("humanised_batch_v2")
   playback.runBatch(features,{_,data ->
    val chunk=data.getString("text");sizes.add(characterCount(chunk));output.append(chunk)
    val n=characterCount(chunk);val i=data.getInt("index")
    JSONObject().put("id",i.toString()).put("index",i).put("applied",n).put("next_index",i+n).put("state","done").put("complete",true)
   },{_,_,_->},{},{"s"})
   assertEquals(if(extended)listOf(128,2)else listOf(64,64,2),sizes);assertEquals(text,output.toString())
  }
 }
}
