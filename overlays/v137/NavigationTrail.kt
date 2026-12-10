package ru.keyquest.core

/** Restorable pages only. Transient attempts never become replayable entries. */
class NavigationTrail<T>(private val key:(T)->String){
    private val history=mutableListOf<T>()
    var current:T?=null
        private set
    val depth:Int get()=history.size
    fun enter(next:T?){
        val old=current
        if(next==null){
            if(old!=null)history.add(old)
            current=null
            return
        }
        if(old!=null&&key(old)==key(next)){current=next;return}
        val previous=history.indexOfLast{key(it)==key(next)}
        if(previous>=0){
            while(history.size>previous)history.removeAt(history.lastIndex)
        }else if(old!=null)history.add(old)
        current=next
    }
    fun replace(next:T?){current=next}
    fun back():T?{
        if(history.isEmpty())return null
        return history.removeAt(history.lastIndex).also{current=it}
    }
    fun clear(){history.clear();current=null}
}
