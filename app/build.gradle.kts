plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "de.backbeat.tv"
    compileSdk = 34
    defaultConfig {
        applicationId = "de.backbeat.tv"
        minSdk = 22
        targetSdk = 34
        // Versionsnummer zählt bei jedem GitHub-Bau automatisch hoch
        versionCode = System.getenv("GITHUB_RUN_NUMBER")?.toIntOrNull() ?: 1
        // Alpha -> Beta -> 1.0: hier anpassen
        versionName = "0.1.0-alpha"
    }
    signingConfigs {
        // Fester Schlüssel: jede APK hat dieselbe Signatur, die App lässt sich also einfach überschreiben
        create("fixed") {
            storeFile = file("debug.keystore")
            storePassword = "android"
            keyAlias = "androiddebugkey"
            keyPassword = "android"
        }
    }
    buildTypes {
        getByName("debug") {
            signingConfig = signingConfigs.getByName("fixed")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation("org.nanohttpd:nanohttpd:2.3.1")
}
