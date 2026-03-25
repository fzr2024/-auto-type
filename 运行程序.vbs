Set objShell = CreateObject("WScript.Shell")
Set objFSO = CreateObject("Scripting.FileSystemObject")

' 获取当前脚本所在目录
strScriptPath = WScript.ScriptFullName
strCurrentDir = objFSO.GetParentFolderName(strScriptPath)

' 隐藏窗口运行 Python 程序
objShell.CurrentDirectory = strCurrentDir
objShell.Run "python main.py", 0, False

' 显示提示信息（可选）
' MsgBox "智能模拟键入助手已启动！", 64, "启动成功"
