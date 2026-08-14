# based on katas starting here : https://www.codewars.com/kata/58708934a44cfccca60000c4/solutions/python
''' 
This Kata Series is based on a fictional story about a computer scientist and engineer who owns a firm 
that sells a toy robot called MyRobot which can interpret its own (esoteric) programming language called 
RoboScript. Naturally, this Kata Series deals with the software side of things 
 - About section from kata linked above
'''
import re

def highlight(code):
    # highlights syntax for esolang
    out = ""
    closeTerm = '</span>'
    colourDict = {"F" : '<span style="color: pink">',
                  "L" : '<span style="color: red">',
                  "R" : '<span style="color: green">',
                  "num": '<span style="color: orange">'}
    term = False
    nums = [str(i) for i in range(0,10)]
    for i in range(len(code)):
        char = code[i]
        if char in nums:
            lookup = "num"
        else:
            lookup = char
        if (code[i-1] == char or (code[i-1] in nums and code[i] in nums)) and i :
            out += char
        elif term:
            try:
                out += closeTerm + colourDict[lookup] + char
            except:
                out += closeTerm + char
                term = False
        else:
            try:
                out += colourDict[lookup] + char
                term = True
            except:
                out += char
    if term:
        out += closeTerm 
    return out

def execute(code): 
    print(code)
    # L,F and R in highlight are directions (left forward and right)
    # Returns a string reperesentation of path travelled (based on code provided)
    code = extend_brackets(code)
    print(code)
    if "P" in code:
        print("Code not valid")
        raise
    path = [(0,0)]
    xPos = 0
    yPos = 0
    direction = [(0 , -1),(1 , 0),(0 ,1),(-1, 0)]
    #              N        E       S       W
    facing = 1
    for term in code:
        if term == 'R':
            facing += 1
            if facing > 3:
                facing = 0
        elif term == 'L':
            facing -= 1
            if facing < 0:
                facing = 3
        elif term == 'F':
            xPos += direction[facing][0]
            yPos += direction[facing][1]

            path.append((xPos,yPos))
    out = ""
    return "\r\n".join(resolve_path(path))

def extend_brackets(code):
    current,patterns = identify_patterns(code)
    resolved = resolve_brackets(current,patterns)
    print(f"{code} extended to {resolved}")
    return resolved

def resolve_brackets(brackets,patterns=dict(),parentalStack = []):
    out = ""
    for item in brackets:
        if type(item) == list:
            newItem = resolve_brackets(item,patterns)
        elif type(item) == int:
            if item:
                newItem = newItem * (item-1)
            else:
                out = out.removesuffix(newItem)
                continue
        elif len(item) > 1:
            identifier = ''.join([i for i in item if i.isdigit()])
            print("\t"*len(parentalStack) + f"Searching for pattern {identifier}")
            newItem = patterns[identifier]
            parentalStack.append(identifier)
            if type(newItem) != str:
                try:
                    patterns[identifier] = resolve_brackets(newItem,parentalStack=parentalStack)
                    print("\t"*(len(parentalStack)+1) + f"P{identifier} = {patterns[identifier]}")
                    # try to resolve without patterns (i.e it may not be rescursive)
                except KeyError as e:
                    unsolvedID = e.args[0]
                    print("\t"*len(parentalStack) + f"Attempting to resolve P{unsolvedID} for {parentalStack}")
                    if unsolvedID in parentalStack:
                        parentalStack.append(unsolvedID)
                        print("\t"*len(parentalStack) + f"Recursion detected in following patterns : {'->'.join(parentalStack)}")
                        for item in parentalStack:
                            patterns[item] = "Forbidden"
                        parentalStack = [] 
                    else:
                        parentalStack.append(unsolvedID)
                        patterns[unsolvedID] = resolve_brackets(patterns[unsolvedID],patterns,parentalStack)
                        print(f"\tP{unsolvedID} resolved")
                        parentalStack = [] 
                newItem = patterns[identifier]
        else:
            newItem = item
        out += str(newItem)
    if "Forbidden" in out:
        raise RecursionError
    return out

def resolve_path(path):
    minY = min([coord[1] for coord in path])
    minX = min([coord[0] for coord in path])
    correctedPath = []
    for coord in path:
        if coord not in correctedPath:
            correctedPath.append((coord[0]-minX,coord[1]-minY))
    xRange = max([coord[0] for coord in correctedPath]) + 1
    yRange = max([coord[1] for coord in correctedPath]) + 1
    grid = [[' ']* xRange for i  in range(yRange)]
    for coord in correctedPath:
        x= coord[0]
        y= coord[1]
        grid[y][x] = "*"
    output = []
    for row in grid:
        output.append("".join(row))
        # print("".join(row))
    return output

def identify_patterns(code) -> dict:
    # can declare a pattern with p and q (to open and close statement)
    # include an identifier number
    # can call a pattern with a P followed by the identifier number
    # returns a dictionary with identifiers and patterns contained
    stack = []
    current = []
    numbers = (re.findall(r'\d+',code))
    isNumber,previous,pattern,patternCall = False,False,False,False
    currentId = "null"
    patternDict = dict()
    for char in code:
        if char in [str(i) for i in range(0,10)] and not isNumber:
            isNumber = True
            number = numbers.pop(0)
            if pattern:
                currentId = number
                pattern = False
            elif patternCall:
                current.append(f"P{number}")
                patternCall = False
                continue
            else:
                current.append(int(number))
            continue
        elif char in [str(i) for i in range(0,10)] and isNumber:
            continue
        elif char not in [str(i) for i in range(0,10)] and isNumber:
            isNumber = False
        if char == "P":
            patternCall = True
        elif char == "p":
            pattern = True
            stack.append(current)
            current = []
        elif char == "q":
            pattern = False
            previous = stack.pop()
            if currentId in patternDict:
                print(f"Pattern {currentId} already declared")
                raise
            patternDict[currentId] = current
            current = previous
            # clears current so patterns can be added to dict instead
        elif char == "(":
            stack.append(current)
            current = []
        elif char == ")":
            previous = stack.pop()
            previous.append(current)
            current = previous
        else:
            current.append(char)
    keyList = list(patternDict.keys())
    # to solve inconsistent error where dict claimed ot be changing sizes durign runtime
    for item in keyList:
        try:
            patternDict[item] = resolve_brackets(patternDict[item],patternDict)
        except:
            print(f"\t{item} = Forbidden")

    return current,patternDict


execute('''p761R4R4(R2F7)8FRqp104P753L4F((F8LF13RRRF12LF2L)9L)14RR1RR((F2LF5LF8R4)13R)6LR4qRL(R(F8LF13RRRF12LF2L)14)3RR5p168R9F(LF1)1F7FFL((F5LF7LF3R2)6(F5LF7LF3R2)6)13LR1FF(LR)17LL3qp753LF2((F9LF1LF7R8)1L)9LRP889F6F((F3RF5L)2R8)15F1FFL5((F4LF7LF0R7)7(F8LF13RRRF12LF2L)1)15L6RRR(R(F2LF7LF8R7)5)13L1L1qP135p135LF7(FR7)2F9F9FL5((F8LF13RRRF12LF2L)6L)2LR2FR8(F9(F4LF8LF1R7)6)14F0R5qp140RF0(L8(F3RF5L)1)12FF8P868P104qP168p889L0R(RR)6RR8LR(L0F)3LLL4F(L(F3RF5L)6)18FLP406qp406F2F2((F8LF13RRRF12LF2L)14R8)5L8LP761FL8(L6R2)11L7F9qp868R6R(L5(F2LF4LF7R1)9)17LRP140q''')

