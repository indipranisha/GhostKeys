package dev.ghostkeys.receiver
import org.junit.Test
import org.junit.Assert.*
class TransferTelemetryTest {
 @Test fun ratesUseAcknowledgedTextAndResetSafely() {
  val s=TransferRateSampler()
  s.sample(TransferSnapshot(0,0,0),1000)
  val measured=s.sample(TransferSnapshot(2,8,12),3000)
  for(unit in listOf("6 B/s","4.0 char/s","1.0 words/s","240 char/min","60 words/min"))assertTrue(measured,measured.contains(unit))
  assertTrue(s.sample(TransferSnapshot(0,0,0),4000).startsWith("0 B/s"))
 }
}
