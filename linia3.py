import arcpy

arcpy.env.workspace = r"C:\Users\student\Downloads\Nowy folder\MyProject\MyProject.gdb"
WarstwaPKT = "fc_2014_PL_PZGiK_336_2261_OT_SWRS_L"

ListCoorLine = []
cursor = arcpy.da.SearchCursor(WarstwaPKT, ["SHAPE@"])
i = 0
for row in cursor:
    geom = row[0]
    print("--- Obiekt {i} ---")
    ListCoorObiekt = []
    for part in geom:
        print("  Część obiektu: ")
        for pnt in part:
            if pnt
                print(f" Wierzchołek: X={pnt.X}, Y={pnt.Y}")   
                ListCoorObiekt.append(ListCoorLine)
del cursor