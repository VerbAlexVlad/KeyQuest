package ru.keyquest.app

import android.content.SharedPreferences
import org.json.JSONArray
import java.util.Calendar
import java.util.GregorianCalendar
import java.util.TimeZone
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/** Counts completed, saved diagnostic attempts; never estimates playing time. */
class ActivityDays(private val prefs:SharedPreferences) {
    enum class Kind { RHYTHM, READING, DUO, EXPRESSION }
    data class Day(val epochDay:Int,val counts:List<Int>){
        init{
            require(epochDay in 0..2932896)
            require(counts.size==Kind.values().size&&counts.all{it in 0..MAX_COUNT})
            require(counts.any{it>0})
        }
        val total:Int get()=counts.sum()
    }
    data class Period(val days:List<Day>,val totals:List<Int>){
        val total:Int get()=totals.sum()
        val activeDays:Int get()=days.size
    }
    companion object{
        const val KEY="activity_days_v1"
        const val LIMIT=366
        private const val MAX_COUNT=100000
        private const val DAY_MS=86400000L
        private val utc=TimeZone.getTimeZone("UTC")
        fun localDay(now:Long=System.currentTimeMillis(),zone:TimeZone=TimeZone.getDefault()):Int{
            val local=Calendar.getInstance(zone).apply{timeInMillis=now}
            val midnight=GregorianCalendar(utc).apply{
                clear()
                set(local.get(Calendar.YEAR),local.get(Calendar.MONTH),local.get(Calendar.DAY_OF_MONTH))
            }
            return (midnight.timeInMillis/DAY_MS).toInt()
        }
        fun label(day:Int):String=SimpleDateFormat("dd.MM.yyyy",Locale.ROOT).apply{timeZone=utc}.format(Date(day*DAY_MS))
        private fun decode(raw:String):List<Day>{
            require(raw.length<=40000)
            val root=JSONArray(raw)
            require(root.length()<=LIMIT)
            val out=ArrayList<Day>()
            for(i in 0 until root.length()){
                val row=root.getJSONArray(i)
                require(row.length()==5)
                val v=List(5){j->val x=row.get(j);require(x is Int);x}
                val day=Day(v.first(),v.drop(1))
                require(out.isEmpty()||out.last().epochDay<day.epochDay)
                out.add(day)
            }
            return out
        }
        private fun encode(days:List<Day>):String{
            val out=JSONArray()
            days.forEach{out.put(JSONArray(listOf(it.epochDay)+it.counts))}
            return out.toString()
        }
        fun validate(raw:String){decode(raw)}
        fun period(days:List<Day>,today:Int,length:Int):Period{
            require(length in 1..LIMIT)
            val selected=days.filter{it.epochDay in (today-length+1)..today}
            return Period(selected,List(Kind.values().size){i->selected.sumOf{it.counts[i]}})
        }
        fun streak(days:List<Day>,today:Int):Int{
            val active=days.map{it.epochDay}.toSet()
            var d=if(today in active)today else today-1
            var count=0
            while(d in active){count++;d--}
            return count
        }
        fun bestStreak(days:List<Day>,today:Int):Int{
            var best=0
            var count=0
            var previous:Int?=null
            for(day in days.filter{it.epochDay<=today}.sortedBy{it.epochDay}){
                count=if(previous==day.epochDay-1)count+1 else 1
                best=maxOf(best,count)
                previous=day.epochDay
            }
            return best
        }
    }
    fun all():List<Day> = decode(prefs.getString(KEY,"[]")?:"[]")
    /** Use the same editor/commit as the practice history: neither counts alone. */
    fun stage(editor:SharedPreferences.Editor,kind:Kind,day:Int=localDay()){
        require(day in 0..2932896)
        val data=all().associateBy{it.epochDay}.toMutableMap()
        val counts=(data[day]?.counts?:List(Kind.values().size){0}).toMutableList()
        counts[kind.ordinal]=(counts[kind.ordinal]+1).coerceAtMost(MAX_COUNT)
        data[day]=Day(day,counts)
        val raw=encode(data.values.sortedBy{it.epochDay}.takeLast(LIMIT))
        validate(raw)
        editor.putString(KEY,raw)
    }
}
