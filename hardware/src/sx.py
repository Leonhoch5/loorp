import re
def parse(s):
    tok=re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+',s); st=[[]]
    for t in tok:
        if t=='(' : st.append([])
        elif t==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(t)
    return st[0][0]
