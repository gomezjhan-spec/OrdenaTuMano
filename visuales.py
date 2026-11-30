"""Ilustraciones vectoriales originales para Tkinter."""
from cartas import FIGURAS


def redondeado(c, x, y, x2, y2, r=8, **opciones):
    """Rectángulo suavizado con curvas cuadráticas."""
    r = min(r, (x2-x)/2, (y2-y)/2)
    puntos = (x+r,y, x2-r,y, x2,y, x2,y+r, x2,y2-r, x2,y2,
              x2-r,y2, x+r,y2, x,y2, x,y2-r, x,y+r, x,y)
    return c.create_polygon(*puntos, smooth=True, splinesteps=12, **opciones)


def dibujar_mesa(c, w, h):
    """Fieltro estilizado, marco fino y líneas de profundidad."""
    c.create_rectangle(0, 0, w, h, fill="#112f29", outline="")
    for i in range(12):
        margen = 4+i*3
        color = f"#{18+i:02x}{54+i*2:02x}{43+i:02x}"
        redondeado(c, margen, margen, w-margen, h-margen, 20,
                   fill=color, outline="")
    redondeado(c, 12, 12, w-12, h-12, 16, fill="", outline="#42695a", width=2)
    redondeado(c, 21, 21, w-21, h-21, 12, fill="", outline="#35594b")
    c.create_oval(w*.17, h*.19, w*.83, h*.81, outline="#416656", width=1)
    c.create_text(w/2, h/2, text="♠", fill="#35594b", font=("Segoe UI Symbol", 74))


def dibujar_carta(c, x, y, w, h, carta=None, borde="#c8d2bd"):
    """Carta marfil con esquinas suaves, dorso grabado y sombras."""
    r = min(9, w*.12)
    redondeado(c, x+3,y+5,x+w+3,y+h+5,r,fill="#0b2520",outline="")
    redondeado(c,x,y,x+w,y+h,r,fill="#faf7ed" if carta else "#163b3c",
               outline=borde,width=2)
    if carta is None:
        redondeado(c,x+5,y+5,x+w-5,y+h-5,r*.7,fill="#224847",outline="#b6a06e")
        redondeado(c,x+9,y+9,x+w-9,y+h-9,r*.5,fill="",outline="#587b70")
        cx,cy=x+w/2,y+h/2
        for dx,dy in ((0,-h*.20),(0,h*.20)):
            c.create_polygon(cx+dx,cy+dy-5,cx+dx+4,cy+dy,cx+dx,cy+dy+5,cx+dx-4,cy+dy,
                             fill="#7d987f",outline="")
        c.create_polygon(cx,cy-h*.18,cx+w*.24,cy,cx,cy+h*.18,cx-w*.24,cy,
                         fill="#193735",outline="#d8bc83",width=1)
        c.create_text(cx,cy,text="♠",fill="#d8bc83",font=("Segoe UI Symbol",max(9,int(w*.25))))
        return
    palo,valor=carta
    letra=str(FIGURAS.get(valor,valor))
    color="#a92b40" if palo in ("♥","♦") else "#172b2b"
    tam=max(8,int(w*.17))
    c.create_text(x+7,y+5,text=letra+palo,anchor="nw",fill=color,font=("Segoe UI Symbol",tam,"bold"))
    c.create_text(x+w-7,y+h-5,text=letra+palo,anchor="se",fill=color,font=("Segoe UI Symbol",tam,"bold"))
    if valor in (1,11,12,13):
        redondeado(c,x+w*.24,y+h*.25,x+w*.76,y+h*.75,5,fill="",outline="#d8cdb4")
        c.create_text(x+w/2,y+h*.43,text=letra,fill=color,font=("Georgia",max(12,int(w*.36)),"bold"))
        c.create_text(x+w/2,y+h*.62,text=palo,fill=color,font=("Segoe UI Symbol",max(10,int(w*.24))))
    else:
        filas=(valor+1)//2
        for i in range(valor):
            fila=i//2
            solo=i==valor-1 and valor%2
            cx=x+w*(.5 if solo else .34 if i%2==0 else .66)
            cy=y+h*(.29+.42*fila/max(1,filas-1))
            c.create_text(cx,cy,text=palo,fill=color,font=("Segoe UI Symbol",max(8,int(w*.18))))
