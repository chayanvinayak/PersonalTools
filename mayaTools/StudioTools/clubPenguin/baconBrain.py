import sys,msvcrt
if "Z:/art_tools/python" not in sys.path:
    sys.path.append("Z:/art_tools/python")
    
import alienbrainCmdLine

#alienbrainCmdLine.logon()




username = raw_input("Enter username: ")
password = raw_input("Enter password: ")
print alienbrainCmdLine.logonAlias (str(username), str(password), "pim", repoName="vidia")

