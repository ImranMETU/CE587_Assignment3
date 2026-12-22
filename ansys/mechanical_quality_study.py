import os
from System.IO import File,Directory,Path
from Ansys.Mechanical.DataModel.Enums import ShellBodyDimension,Model2DBehavior
cfg=[x for x in ExtAPI.Application.SolveConfigurations if x.Name=="My Computer"][0].SolveProcessSettings
old=(cfg.MaxNumberOfCores,cfg.DistributeSolution,cfg.UseSharedLicense)
result=[]
try:
 cfg.MaxNumberOfCores=2
 cfg.DistributeSolution=False
 cfg.UseSharedLicense=True
 for case in ["quality2","quality4","quality8"]:
  imp=Model.GeometryImportGroup.Children[0]
  imp.FilePath=r"VALIDATION_ANSYS_ROOT/"+case+"/mesh.cdb"
  imp.Import()
  body=Model.Geometry.Children[0].Children[0]
  body.Dimension=ShellBodyDimension.Two_D
  body.Behavior=Model2DBehavior.AxiSymmetric
  ExtAPI.DataModel.Project.SaveAs(r"VALIDATION_ANSYS_ROOT/mechanical/"+case+".mechdat",True)
  analysis=Model.Analyses[0]
  analysis.Solve(True,"My Computer")
  target=r"VALIDATION_ANSYS_ROOT/evidence/"+case
  if not Directory.Exists(target): Directory.CreateDirectory(target)
  source=analysis.SolverFilesDirectory
  for filename in ["file.rst","file.err","solve.out","ds.dat"]:
   File.Copy(Path.Combine(source,filename),Path.Combine(target,filename),True)
  ExtAPI.DataModel.Project.SaveAs(r"VALIDATION_ANSYS_ROOT/mechanical/"+case+".mechdat",True)
  result.append(case+":"+str(analysis.Solution.Status))
finally:
 cfg.MaxNumberOfCores,cfg.DistributeSolution,cfg.UseSharedLicense=old
"|".join(result)
