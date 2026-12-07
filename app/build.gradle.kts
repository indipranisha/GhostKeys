plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}
android {
    namespace = "dev.ghostkeys.sender"
    compileSdk = 36
    defaultConfig {
        applicationId = "dev.ghostkeys.sender"
        minSdk = 31
        targetSdk = 36
        versionCode = 2003001
        versionName = "2.3.1"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }
    buildFeatures { compose = true; buildConfig = true }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
    buildTypes {
        getByName("debug") {
            val preview = providers.gradleProperty("ghostkeysPreview").orNull == "true"
            buildConfigField("boolean", "IS_PREVIEW", preview.toString())
            if (preview) {
                applicationIdSuffix = ".preview"
                manifestPlaceholders["appLabel"] = "GhostKeys Sender Preview"
            } else {
                manifestPlaceholders["appLabel"] = "GhostKeys Sender"
            }
        }
        getByName("release") {
            isMinifyEnabled = false
            val preview = providers.gradleProperty("ghostkeysPreview").orNull == "true"
            buildConfigField("boolean", "IS_PREVIEW", preview.toString())
            if (preview) {
                applicationIdSuffix = ".preview"
                manifestPlaceholders["appLabel"] = "GhostKeys Sender Preview"
            } else {
                manifestPlaceholders["appLabel"] = "GhostKeys Sender"
            }
        }
    }
    packaging {
        // Retain the previous APK download size when raising minSdk to 31.
        dex { useLegacyPackaging = true }
        resources.excludes += setOf("META-INF/versions/**", "META-INF/DEPENDENCIES", "META-INF/LICENSE*", "META-INF/NOTICE*", "META-INF/*.SF", "META-INF/*.RSA", "META-INF/*.DSA")
    }
    lint { abortOnError = true }
    testOptions { unitTests.isReturnDefaultValues = true }
}
dependencies {
    implementation(platform("androidx.compose:compose-bom:2025.09.01"))
    implementation("androidx.activity:activity-compose:1.11.0")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.9.4")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.9.4")
    implementation("androidx.core:core-splashscreen:1.0.1")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.foundation:foundation")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.10.2")
    implementation("com.github.mwiede:jsch:2.28.0")
    implementation("org.bouncycastle:bcprov-jdk18on:1.85.2")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("com.google.android.gms:play-services-code-scanner:16.1.0")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.jetbrains.kotlinx:kotlinx-coroutines-test:1.10.2")
    testImplementation("org.json:json:20250517")
    androidTestImplementation(platform("androidx.compose:compose-bom:2025.09.01"))
    androidTestImplementation("androidx.test.ext:junit:1.3.0")
    androidTestImplementation("androidx.test:runner:1.7.0")
    androidTestImplementation("androidx.compose.ui:ui-test-junit4")
    androidTestImplementation("com.squareup.okhttp3:mockwebserver:4.12.0")
    debugImplementation("androidx.compose.ui:ui-test-manifest")
}
