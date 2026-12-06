plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}
val receiverPreview = providers.gradleProperty("ghostkeysReceiverPreview").orNull == "true"
android {
    namespace = "dev.ghostkeys.receiver"
    compileSdk = 36
    defaultConfig {
        applicationId = if (receiverPreview) "dev.ghostkeys.receiver.preview" else "dev.ghostkeys.receiver"
        buildConfigField("boolean", "IS_PREVIEW", receiverPreview.toString())
        manifestPlaceholders["appLabel"] = if (receiverPreview) "GhostKeys Receiver Preview" else "GhostKeys Receiver"
        minSdk = 31
        targetSdk = 36
        versionCode = 2003000
        versionName = "2.3.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }
    buildFeatures { buildConfig = true }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
    buildTypes { release { isMinifyEnabled = false } }
    packaging {
        // Retain the previous APK download size when raising minSdk to 31.
        dex { useLegacyPackaging = true }
        resources.excludes += setOf("META-INF/versions/**", "META-INF/DEPENDENCIES", "META-INF/LICENSE*", "META-INF/NOTICE*", "META-INF/*.SF", "META-INF/*.RSA", "META-INF/*.DSA")
    }
    lint { abortOnError = true }
    testOptions { unitTests.isReturnDefaultValues = true }
}
dependencies {
    implementation("com.google.zxing:core:3.5.4")
    implementation("org.apache.sshd:sshd-core:2.20.1")
    implementation("org.slf4j:slf4j-nop:1.7.36")
    testImplementation("com.github.mwiede:jsch:2.28.0")
    androidTestImplementation("com.github.mwiede:jsch:2.28.0")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20250517")
    androidTestImplementation("androidx.test.ext:junit:1.3.0")
    androidTestImplementation("androidx.test:runner:1.7.0")
}
