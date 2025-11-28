import re,copy
#"duplicates": ["4209", "4301", "4302", "4303", "4304", "4305", "4306", "4307", "4308", "4309", "4310", "4343", "4413", "10782", "14209"]
fileHandle = open(r'Z:\pim\Maya\jsonData\penguin_items_new.json',"r")
content = fileHandle.read()
fileHandle.close()
text = copy.copy(content)
#dups =  re.findall(r',[\s]*"duplicates"[^\]]+\]', text)
newContent = re.sub(r',[\s]*"duplicates"[^\]]+\]',r'', text)


fileHandle = open(r'Z:\pim\Maya\jsonData\penguin_items_new.json',"w")
fileHandle.write(newContent)
fileHandle.close()
#print re.findall(r',[\s]*"duplicates"[\s]*\:\[\s]*\[[^\]]+\]', text)

