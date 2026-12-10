package dev.ghostkeys.sender
import org.junit.Assert.*
import org.junit.Test
class PreferenceBoundsTest {
 @Test fun numericStepperLimitsMatchValidation() {
  assertEquals(800,numericLimit("Words per minute"));assertEquals(128,numericLimit("Batch size"));assertEquals(100,numericLimit("Rate %"));assertEquals(10000,numericLimit("N chars (0 = off)"))
  assertTrue(transientErrorStatus("GK-NET-1001 · Check connection"))
  assertEquals(800,steppedValue("Words per minute",Int.MAX_VALUE,1));assertEquals(1,steppedValue("Words per minute",Int.MIN_VALUE,-1))
  assertEquals(128,steppedValue("Batch size",128,1));assertEquals(2,steppedValue("Batch size",2,-1))
  Config(batchSize=128,wpm=800).validate()
  for(size in listOf(1,129))try{Config(batchSize=size).validate();fail("Out of range accepted")}catch(_:IllegalArgumentException){}
 }
}
