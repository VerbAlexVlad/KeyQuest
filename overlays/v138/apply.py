from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old,s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
patch(core/"RepertoireXml.kt","private fun download(url:String):ByteArray","fun download(url:String):ByteArray")
patch(app/"MainActivity.kt","else RepertoireXml.fetchChoices(entry.url,entry.title,entry.composer)","else OfflineScores(this).open(entry.url,entry.title,entry.composer)")
(app/"OfflineScores.kt").write_text(r'''package ru.keyquest.app

import android.content.Context
import java.io.File
import java.security.MessageDigest
import ru.keyquest.core.RepertoireXml

/** Bounded, private, disposable cache; source identity stays unchanged. */
internal class OfflineScores(context:Context){
    private val dir=File(context.cacheDir,"repertoire-scores-v1")
    private fun key(url:String)=MessageDigest.getInstance("SHA-256")
        .digest(url.toByteArray(Charsets.UTF_8)).joinToString(""){"%02x".format(it.toInt() and 255)}
    fun open(url:String,title:String,composer:String):RepertoireXml.Choices=synchronized(lock){
        val file=File(dir,key(url)+".bin")
        if(file.isFile){
            val cached=runCatching{
                require(file.length() in 1..8L*1024*1024)
                RepertoireXml.choices(file.readBytes(),title,composer,url)
            }.getOrNull()
            if(cached!=null&&cached.available.isNotEmpty()){
                file.setLastModified(System.currentTimeMillis())
                return@synchronized cached
            }
            file.delete()
        }
        val bytes=RepertoireXml.download(url)
        val parsed=RepertoireXml.choices(bytes,title,composer,url)
        if(parsed.available.isNotEmpty())runCatching{
            dir.mkdirs()
            val tmp=File(dir,key(url)+".tmp")
            try{
                tmp.writeBytes(bytes)
                if(tmp.renameTo(file)){
                    val files=dir.listFiles().orEmpty().filter{it.extension=="bin"}.sortedByDescending{it.lastModified()}
                    var total=0L
                    for((index,item) in files.withIndex()){
                        total+=item.length()
                        if(index>=100||total>64L*1024*1024)item.delete()
                    }
                }
            }finally{tmp.delete()}
        }
        parsed
    }
    companion object{private val lock=Any()}
}
''',encoding="utf-8")
patch(root/"app/build.gradle.kts",'versionName = "3.8.113-glossary-navigation"','versionName = "3.8.114-offline-scores"')
patch(root/"app/build.gradle.kts","versionCode = 139","versionCode = 140")
print("3.8.114: bounded offline cache for successfully parsed catalogue scores.")
