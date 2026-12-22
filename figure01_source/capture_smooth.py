import os
import traceback

with open(os.path.join(root, "meshing_capture.log"),"w") as log:
    try:
        bodies = Model.Geometry.GetChildren(DataModelObjectCategory.Body, True)
        if len(bodies) < 1:
            raise RuntimeError("No geometry in ANSYS Meshing")
        log.write("Body count: %d\n" % len(bodies))
        Model.Geometry.Activate()
        view = ExtAPI.Graphics.ViewOptions
        view.ShowMesh = False
        view.ShowTriad = False
        view.ShowRuler = False
        ExtAPI.Graphics.Camera.ViewVector = Vector3D(0.0, -1.0, 1.35)
        ExtAPI.Graphics.Camera.UpVector = Vector3D(0.0, 0.0, 1.0)
        ExtAPI.Graphics.Camera.SetFit()
        ExtAPI.Graphics.GlobalLegendSettings.ShowDateAndTime = False
        settings = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
        settings.Width = 2200
        settings.Height = 2200
        settings.CurrentGraphicsDisplay = False
        settings.Background = GraphicsBackgroundType.White
        settings.Capture = GraphicsCaptureType.ImageOnly
        ExtAPI.Graphics.ExportImage(os.path.join(root, "meshing_geometry_smooth.png"), GraphicsImageExportFormat.PNG, settings)
        log.write("Viewport mesh visibility: %s\n" % view.ShowMesh)
    except Exception:
        log.write(traceback.format_exc())
        raise


