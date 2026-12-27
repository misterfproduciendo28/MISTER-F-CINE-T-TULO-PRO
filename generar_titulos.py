"""Mister F Cine Titulo Pro - genera plantillas Fusion (.setting) y el paquete .drfx"""
import zipfile

GOLD=[(0,(.55,.36,.08)),(.45,(1,.87,.45)),(.55,(.78,.55,.15)),(1,(1,.95,.7))]
SILVER=[(0,(.45,.48,.52)),(.45,(1,1,1)),(.55,(.62,.66,.72)),(1,(.95,.97,1))]
WHITE=[(0,(1,1,1)),(1,(1,1,1))]

# nombre, texto1, fuente, estilo, tam, texto2, fuente2, degradado, color linea, glow, zoom, slide, escritura
T=[
("Cinematic Trailer","CINEMATIC\\nTRAILER","Cinzel","Bold",.085,"","Montserrat",SILVER,(.1,.5,1),.35,.15,0,0),
("Firma Mister F","Mister F","Great Vibes","Regular",.17,"PRODUCIENDO","Montserrat",SILVER,(.85,.05,.05),.15,0,0,1),
("The Legend","LEGEND","Cinzel","Bold",.12,"T H E","Cinzel",GOLD,(.85,.62,.2),.3,.08,0,0),
("Blockbuster","BLOCKBUSTER","Anton","Regular",.13,"T I T L E S","Oswald",SILVER,(.9,.08,.05),0,0,.12,0),
("Dream Big","Dream Big","Great Vibes","Regular",.18,"","Montserrat",GOLD,(1,.7,.15),.6,0,0,1),
("Gotico Real","Nocturna","UnifrakturMaguntia","Regular",.15,"CAPITULO I","Cinzel",WHITE,(.55,.02,.05),.2,.1,0,0),
]

def v(x):
    if isinstance(x,str): return f'"{x}"'
    if isinstance(x,tuple): return "{ %g, %g }"%x
    return str(x)
def I(**k): return "".join(f"{n} = Input {{ Value = {v(x)}, }},\n" for n,x in k.items())
def link(name,op,out="Output"): return f'{name} = Input {{ SourceOp = "{op}", Source = "{out}", }},\n'
def expr(name,e): return f'{name} = Input {{ Expression = "{e}", }},\n'
def tool(n,kind,body,extra=""): return f"{n} = {kind} {{\nInputs = {{\n{body}}},\n{extra}}},\n"
FRAME=I(UseFrameFormatSettings=1,Width=1920,Height=1080)

def text(n,s,font,style,size,y,grad):
    stops=", ".join("[%g] = { %g, %g, %g, 1 }"%(p,*c) for p,c in grad)
    body=FRAME+I(StyledText=s,Font=font,Style=style,Size=size,Center=(.5,y),Type1=2,Enabled3=1)
    body+=f"ShadingGradient1 = Input {{ Value = Gradient {{ Colors = {{ {stops} }} }}, }},\n"
    return tool(n,"TextPlus",body)

def slider(n,label,d,hi):
    return (f'{n} = {{ LINKID_DataType = "Number", INPID_InputControl = "SliderControl", '
            f'LINKS_Name = "{label}", INP_Default = {d}, INP_MinScale = 0, INP_MaxScale = {hi}, }},\n')

def build(name,s1,f1,st,size,s2,f2,grad,col,glow,zoom,slide,write):
    p="(1-(1-min(max((time-comp.RenderStart)/max(1,DurIn),0),1))^3)"
    out="min(max((comp.RenderEnd-time)/max(1,DurOut),0),1)"
    main=text("Principal",s1,f1,st,size,.53,grad)
    if write: main=main.replace("Inputs = {\n","Inputs = {\n"+expr("End",p),1)
    tools=main
    sub_y=.67 if name=="The Legend" else .33
    tools+=text("Secundario",s2,f2,"Regular",.033,sub_y,WHITE)
    tools+=tool("Mascara","RectangleMask",FRAME+I(Center=(.5,.40),Height=.004,SoftEdge=.002)+expr("Width",".55*"+p))
    tools+=tool("Linea","Background",FRAME+I(TopLeftRed=col[0],TopLeftGreen=col[1],TopLeftBlue=col[2])+link("EffectMask","Mascara","Mask"))
    tools+=tool("M1","Merge",link("Background","Linea")+link("Foreground","Principal"))
    tools+=tool("M2","Merge",link("Background","M1")+link("Foreground","Secundario"))
    tools+=tool("Brillo","SoftGlow",link("Input","M2")+I(Gain=glow,XGlowSize=12,Threshold=.3))
    tools+=tool("Vacio","Background",FRAME+I(TopLeftAlpha=0))
    a=(link("Background","Vacio")+link("Foreground","Brillo")
       +I(DurIn=24,DurOut=18,Zoom=zoom,Slide=slide)
       +expr("Blend",f"min({p},{out})")
       +expr("Size",f"1-Zoom*(1-{p})")
       +expr("Center",f"Point(.5, .5-Slide*(1-{p}))"))
    uc="UserControls = ordered() {\n"+slider("DurIn","Entrada (fotogramas)",24,120)+slider("DurOut","Salida (fotogramas)",18,120)+slider("Zoom","Intensidad zoom",zoom,.5)+slider("Slide","Deslizamiento",slide,.5)+"},\n"
    tools+=tool("Animacion","Merge",a,uc)
    pub=[("Principal","StyledText","Texto principal"),("Secundario","StyledText","Texto secundario"),
         ("Principal","Font","Fuente"),("Principal","Style","Estilo"),("Principal","Size","Tamano"),
         ("Principal","CharacterSpacing","Espaciado"),("Principal","Center","Posicion texto"),
         ("Brillo","Gain","Glow"),("Linea","TopLeftRed","Linea rojo"),("Linea","TopLeftGreen","Linea verde"),
         ("Linea","TopLeftBlue","Linea azul"),("Animacion","DurIn","Entrada (fotogramas)"),
         ("Animacion","DurOut","Salida (fotogramas)"),("Animacion","Zoom","Intensidad zoom"),("Animacion","Slide","Deslizamiento")]
    inputs="".join(f'In{i} = InstanceInput {{ SourceOp = "{o}", Source = "{s}", Name = "{n}", }},\n' for i,(o,s,n) in enumerate(pub,1))
    g="MF_"+name.replace(" ","")
    return (f'{{\nTools = ordered() {{\n{g} = GroupOperator {{\nInputs = ordered() {{\n{inputs}}},\n'
            f'Outputs = {{ MainOutput1 = InstanceOutput {{ SourceOp = "Animacion", Source = "Output", }}, }},\n'
            f'Tools = ordered() {{\n{tools}}},\n}},\n}},\nActiveTool = "{g}"\n}}\n')

with zipfile.ZipFile("MisterF_CineTituloPro.drfx","w",zipfile.ZIP_DEFLATED) as z:
    for t in T:
        s=build(*t)
        assert s.count("{")==s.count("}"), t[0]
        z.writestr(f"Edit/Titles/Mister F Cine Titulo Pro/MF {t[0]}.setting",s)
