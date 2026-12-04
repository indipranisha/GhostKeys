package dev.ghostkeys.sender
import org.junit.Assert.*
import org.junit.Test
import kotlinx.coroutines.*
import kotlin.random.Random

class PlaybackTest {
    @Test fun exactInputAndIndependentRandomPauses()= runBlocking {
        suspend fun run(mistakes:Boolean):Pair<List<Long>,String> {
            val waits=mutableListOf<Long>();val result=StringBuilder()
            val p=Playback("abc  def\nghij",Config(wpm=400,countdown=0,frequency=3,pauseMin=50,pauseMax=50,randomPauses=true,mistakes=mistakes,mistakeRate=100),Random(12),Random(9)) { waits.add(it) }
            p.run({c,_ -> result.append(c)},{_,_,_->},{})
            assertEquals(p.text.length,p.cursor)
            return waits to result.toString()
        }
        val plain=run(false);val human=run(true)
        assertEquals("abc  def\nghij",human.second);assertEquals(plain.first,human.first)
        assertTrue(human.first.contains(10L)) // 50ms pauses use 20,20,10.
    }
    @Test fun pausedWaitDoesNotAdvanceOrRepeat()=runBlocking {
        val output=StringBuilder();var sleeps=0;lateinit var p:Playback
        p=Playback("ab",Config(wpm=400,countdown=0,frequency=0),sleep={sleeps++;if(sleeps==3)p.paused=false})
        p.paused=true
        p.run({c,_->output.append(c)},{_,_,_->},{})
        assertEquals("ab",output.toString());assertTrue(sleeps>=3)
    }
    @Test fun uncertainKeyIsNeverRetried()=runBlocking {
        var requests=0;val p=Playback("abc",Config(countdown=0)) {}
        try { p.run({_,_->requests++;error("lost acknowledgement")},{_,_,_->},{});fail() }catch(_:IllegalStateException){}
        assertEquals(1,requests);assertEquals(0,p.cursor)
    }
    @Test fun normalizesNewlinesAndRejectsTabs() {
        assertEquals("a\nb\nc",normalize("a\r\nb\rc"))
        try { normalize("a\tb");fail() }catch(_:IllegalArgumentException){}
        assertEquals(3,characterCount("a😀b"));assertEquals(2,wordCount("a  b\n"))
    }
    @Test fun validatesTimingPortsAndStableVersions() {
        Config(wpm=800,countdown=0).validate()
        try { Config(wpm=801).validate();org.junit.Assert.fail("Accepted 801 WPM") } catch (_:IllegalArgumentException) { }
        assertEquals(3,spaceCount("a  b c"))
        assertEquals(3,sentenceCount("First! Second?\nThird。"))
        for(c in listOf(Config(wpm=0),Config(pauseMin=2000,pauseMax=1000),Config(localPort=0))) {
            try { c.validate();fail() }catch(_:IllegalArgumentException){}
        }
        assertEquals(1003000L,versionNumber("v1.3.0"));assertNull(versionNumber("v1.3.0-beta"))
    }
}
