package dev.ghostkeys.receiver
import org.junit.Assert.*
import org.junit.Test
class DiagnosticCodesTest {
 @Test fun secretsAreNeverEchoedAndSessionsHaveSpecificCodes() {
  val result=DiagnosticCodes.describe("token TOP-SECRET user:pass@192.0.2.1")
  assertTrue(result.startsWith("GK-TOKEN-1005"));assertFalse(result.contains("TOP-SECRET"));assertFalse(result.contains("192.0.2.1"))
  assertTrue(DiagnosticCodes.describe("A typing session is already active").startsWith("GK-SESSION-1012"))
  assertTrue(DiagnosticCodes.describe("Session ended").startsWith("GK-SESSION-1013"))
  assertTrue(DiagnosticCodes.describe("unknown new failure").startsWith("GK-INTERNAL-1099"))
 }
}
