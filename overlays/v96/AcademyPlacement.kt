package ru.keyquest.app

/** Deterministic collision resolver: preserves art size, places controls near anchors.
 * If unusually large text cannot fit, use an accessible list below the artwork.
 */
internal object AcademyPlacement {
    data class Node(val x:Int,val y:Int,val width:Int,val height:Int)
    data class Box(val left:Int,val top:Int,val width:Int,val height:Int){
        val right get()=left+width
        val bottom get()=top+height
        fun intersects(other:Box,gap:Int)=left<other.right+gap&&right+gap>other.left&&
            top<other.bottom+gap&&bottom+gap>other.top
    }
    fun place(width:Int,height:Int,nodes:List<Node>,gap:Int,maxShift:Int):List<Box>?{
        require(width>0&&height>0&&gap>=0&&maxShift>=0)
        val placed=mutableListOf<Box>()
        for(n in nodes){
            if(n.width !in 1..width||n.height !in 1..height)return null
            val left=(n.x-n.width/2).coerceIn(0,width-n.width)
            val top=(n.y-n.height/2).coerceIn(0,height-n.height)
            val candidates=mutableSetOf(top)
            for(b in placed){
                candidates.add(b.top-gap-n.height)
                candidates.add(b.bottom+gap)
            }
            val chosen=candidates.filter{it in 0..(height-n.height)&&kotlin.math.abs(it-top)<=maxShift}
                .sortedBy{kotlin.math.abs(it-top)}
                .map{Box(left,it,n.width,n.height)}
                .firstOrNull{candidate->placed.none{candidate.intersects(it,gap)}}?:return null
            placed.add(chosen)
        }
        return placed
    }
}
