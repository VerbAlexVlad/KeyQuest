from pathlib import Path

gradle = Path("KeyQuest-v2.0/app/build.gradle.kts")
source = gradle.read_text(encoding="utf-8")
for old, new in [
    ('versionName = "3.8.25-performance-audit"', 'versionName = "3.8.26-stable-signing"'),
    ("versionCode = 51", "versionCode = 52"),
]:
    assert source.count(old) == 1, old
    source = source.replace(old, new)

# Explicitly select the same private signing key in CI for both the app
# and its instrumentation APK. Local development retains default debug signing.
source += """
System.getenv("KEYQUEST_SIGNING_KEYSTORE_PATH")?.let { path ->
    android {
        signingConfigs.getByName("debug").apply {
            storeFile = file(path)
            storeType = "PKCS12"
            storePassword = requireNotNull(System.getenv("KEYQUEST_SIGNING_PASSWORD"))
            keyAlias = "keyquest"
            keyPassword = storePassword
        }
    }
}
"""
gradle.write_text(source, encoding="utf-8")
print("3.8.26: explicit persistent preview signing; course and MIDI unchanged.")
