package ru.keyquest.app

import android.content.Context
import java.io.File
import java.io.InputStream
import java.security.MessageDigest
import ru.keyquest.core.RepertoireXml
import ru.keyquest.core.RepertoireMidi

internal class LocalRepertoire(private val context:Context){
    data class Entry(val id:String,val title:String)
    private val dir=File(context.filesDir,"repertoire-imports-v1")
    private val prefs=context.getSharedPreferences("repertoire_imports_v1",Context.MODE_PRIVATE)
    private fun valid(id:String)=id.matches(Regex("[a-f0-9]{64}"))
    private fun file(id:String):File{require(valid(id));return File(dir,id+".bin")}
    fun entries():List<Entry> = prefs.all.mapNotNull{(id,title)->
        if(valid(id)&&title is String&&file(id).isFile)Entry(id,title) else null
    }.sortedBy{it.title.lowercase()}
    private fun choices(data:ByteArray,title:String,id:String):RepertoireXml.Choices{
        val source="local:"+id
        return if(data.size>=4&&String(data,0,4,Charsets.US_ASCII)=="MThd")
            RepertoireMidi.choices(data,title,source)
        else RepertoireXml.choices(data,title,"Локальный файл",source)
    }
    fun open(id:String,title:String):RepertoireXml.Choices{
        val f=file(id);require(f.isFile&&f.length() in 1..8L*1024*1024){"Локальный файл недоступен"}
        return choices(f.readBytes(),title,id)
    }
    fun importFile(input:InputStream,name:String):Entry{
        val out=java.io.ByteArrayOutputStream()
        val buffer=ByteArray(8192)
        while(true){val n=input.read(buffer);if(n<0)break;if(n==0)continue
            require(out.size()+n<=8*1024*1024){"Файл больше 8 МБ"};out.write(buffer,0,n)}
        val data=out.toByteArray()
        require(data.isNotEmpty()){"Пустой файл"}
        val id=MessageDigest.getInstance("SHA-256").digest(data).joinToString(""){ "%02x".format(it.toInt() and 255) }
        val title=name.substringBeforeLast('.',name).filter{!it.isISOControl()}.trim().take(120).ifBlank{"Моё произведение"}
        synchronized(lock){
            entries().firstOrNull{it.id==id}?.let{return it}
            require(entries().size<100){"Лимит 100 локальных файлов"}
            require((dir.listFiles()?.sumOf{it.length()}?:0L)+data.size<=64L*1024*1024){"Лимит локального хранилища 64 МБ"}
            val parsed=choices(data,title,id)
            require(parsed.available.isNotEmpty()){parsed.parts.joinToString("; "){it.name+": "+it.reason}.take(500)}
            dir.mkdirs()
            val dest=file(id)
            val tmp=File(dir,id+".tmp")
            try{
                tmp.writeBytes(data)
                require(tmp.renameTo(dest)){"Не удалось сохранить файл"}
                if(!prefs.edit().putString(id,title).commit()){dest.delete();error("Не удалось сохранить запись")}
            }finally{tmp.delete()}
        }
        return Entry(id,title)
    }
    fun remove(id:String):Boolean=synchronized(lock){
        val f=file(id)
        if(f.exists()&&!f.delete())return@synchronized false
        prefs.edit().remove(id).commit()
    }
    companion object{private val lock=Any()}
}
