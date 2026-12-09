package ru.keyquest.app

/**
 * Coordinate contract for the future full-scene renderer.
 * This is a draft placement grid, not a finished painted map or runtime layout.
 * The actual door positions must be calibrated to the original art asset.
 */
internal object AcademySceneLayout {
    const val WIDTH=1800
    const val HEIGHT=5400
    data class Point(val x:Float,val y:Float)
    data class Anchor(val lesson:Int,val door:Point,val plaque:Point)
    val anchors:List<Anchor>=(1..10).map{n->
        val y=0.93f-(n-1)*0.092f
        val right=n%2==0
        Anchor(n,Point(if(right)0.62f else 0.38f,y),
            Point(if(right)0.80f else 0.20f,y))
    }
    fun scaled(point:Point,width:Float):Point{
        require(width>0f&&width.isFinite())
        require(point.x in 0f..1f&&point.y in 0f..1f)
        return Point(point.x*width,point.y*width*HEIGHT/WIDTH)
    }
}
