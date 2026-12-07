package dev.ghostkeys.sender

import org.junit.Test
class CredentialDestinationTest {
    private val original=Config(host="192.0.2.1",username="previous")
    private val next=original.copy(host="192.0.2.2",username="hid")
    private val secrets=Secrets(password="fixture-password")
    @Test fun explicitlyReenteredIdenticalPasswordIsAllowed() {
        validateCredentialDestination(original,next,secrets,CredentialDestination(next.host,next.username,next.sshPort))
    }
    @Test(expected=IllegalArgumentException::class) fun inheritedPasswordIsNotSilentlyReused() {
        validateCredentialDestination(original,next,secrets,null)
    }
    @Test(expected=IllegalArgumentException::class) fun confirmationCannotFollowAnotherDestination() {
        validateCredentialDestination(original,next,secrets,CredentialDestination(original.host,original.username,original.sshPort))
    }
    @Test(expected=IllegalArgumentException::class) fun differentSshPortNeedsConfirmation() {
        validateCredentialDestination(original,original.copy(sshPort=8022),secrets,null)
    }
    @Test fun unchangedDestinationDoesNotRequireRetyping() {
        validateCredentialDestination(original,original,secrets,null)
    }
}
