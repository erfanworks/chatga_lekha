plugins {
    id("com.android.library")
    id("org.jetbrains.kotlin.android")
}

android {
    // Kotlin package only; the applicationId stays a placeholder until Md picks the name.
    namespace = "com.example.chatga_lekha.ime"
    compileSdk = 36

    defaultConfig {
        minSdk = 24
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    sourceSets {
        // Unit tests read the real assets (rules + seed lexicon).
        getByName("test").resources.srcDir("src/main/assets")
    }
}

kotlin {
    compilerOptions {
        jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
    }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
    // Real org.json on the JVM test classpath (android.jar only has stubs).
    testImplementation("org.json:json:20240303")
}
