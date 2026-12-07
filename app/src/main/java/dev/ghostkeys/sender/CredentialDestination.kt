package dev.ghostkeys.sender

internal data class CredentialDestination(val host:String,val username:String,val sshPort:Int)
internal fun validateCredentialDestination(original:Config,draft:Config,secrets:Secrets,confirmed:CredentialDestination?) {
    val before=CredentialDestination(original.host.trim(),original.username.trim(),original.sshPort)
    val after=CredentialDestination(draft.host.trim(),draft.username.trim(),draft.sshPort)
    require(before==after || (secrets.password.isEmpty() && secrets.privateKey.isEmpty()) || confirmed==after) {
        "Enter credentials for this destination before saving"
    }
}
