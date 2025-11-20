Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

' Get script directory
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)

' Run PySurf.pyw without console window
WshShell.Run "pythonw.exe """ & scriptDir & "\PySurf.pyw""", 0, False

Set WshShell = Nothing
Set fso = Nothing
