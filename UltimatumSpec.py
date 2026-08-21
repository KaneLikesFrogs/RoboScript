# Final part of "Roboscript" katas on codewars : https://www.codewars.com/kata/5a12755832b8b956a9000133
'''
Implements the following (in broad terms):
- White space and indentation support (any white space supported as long as it does not create lonely numbers)
- Comment support (multiline comments opened and closed with /* and */ respectively, single line comments with //)
- Pattern scoping
    - This is a complicated one but essentially each pattern can have its own "scope" so it can contain repeated 
    definitions (provided they are seperate scopes)
    - Below are some tests of this "scoping" in process
'''

import re
class RSUProgram:
    def __init__(self, source):
        print(source)
        self.code = source

    def get_tokens(self):
        ''' 
        gets list of tokens in code does NOT throw errors 
        unless tokens are invalid Aims to remove comments 
        (contained by /* */ or declared on a line by //)
        '''
        print("get_tokens")
        tokenChars = "()pqPFLR"
        comment = False
        lines = self.code.splitlines()
        comments = []
        tokens = []
        currentComment = ""
        currentToken = ""
        
        for line in lines:
            numbers = (re.findall(r'\d+',line))
            number = False
            for i in range(len(line)):
                try:
                    if line[i] == "/" and line[i+1] == "/" and not comment:
                        comments.append(line[i+2:])
                        break
                    if line[i] == "/" and line[i+1] == "*":
                        comment = True
                    if comment:
                        currentComment += line[i]
                    if line[i] == "*" and line[i+1] == "/":
                        comments.append(currentComment[2:-1])
                        currentComment = ""
                        comment = False
                        continue
                except:
                    pass
                if not comment and line[i] in tokenChars:
                    currentToken += line[i]
                    try:
                        nextChar = line[i+1]
                    except:
                        nextChar = "EMPTY"
                    if currentToken in 'pP' and nextChar not in "1234567890":
                        print(f"Patterns MUST have identifiers (without whitespace) : {line} ")
                        raise SyntaxError
                    try:
                        if line[i+1] in "1234567890":
                            number = True
                            newNum = numbers.pop(0)
                            if newNum[0] == '0' and len(newNum) > 1:
                                print("Cannot lead postfixes with 0s")
                                raise
                            currentToken += newNum
                        else:
                            number = False
                    except IndexError:
                        pass
                    except:
                        raise
                    tokens.append(currentToken)
                    currentToken = ""
                elif not comment and line[i] in "1234567890" and line[i-1] not in tokenChars and not number:
                    print(f"Lonely number on '{line}' (cannot have whitespace/comments before numbers)")
                    raise
                elif not line[i].isspace() and not number and not comment and line[i] not in '/*FLRPpq':
                    print(f"char {line[i]} unrecognised on {line} (could be an undeclared comment)")
                    raise
        return list(tokens)

    def convert_to_raw(self, tokens):
        print("convert_to_raw")
        tokens = "".join(tokens)
        # put tokens into RS2 format
        # need to setup scopes as well
        current,patterns = self.identify_patterns(tokens)
        resolved = self.resolve_brackets(current,patterns)
        return list(resolved)

    def identify_patterns(self,code) -> dict:
        '''
        Can declare a pattern with p and q (to open and close statement)\n
        When searching for patterns will look inside current pattern + Pidentifier before regressing a step, 
        this means inner most patterns are resolved first
        '''
        stack = []
        current = []
        numbers = (re.findall(r'\d+',code))
        isNumber,previous,pattern,patternCall,openPattern,openBracket = False,False,False,False,False,False
        currentId = "null"
        scope = []

        patternDict = dict()
        for char in code:
            if char in [str(i) for i in range(0,10)] and not isNumber:
                isNumber = True
                number = numbers.pop(0)
                if pattern:
                    # currentId = "".join(scope[:-1]) + f"P{number}"
                    # scope.append(currentId)
                    currentId = "P" + number 
                    scope.append(currentId)
                    currentId = "".join(scope)
                    pattern = False
                elif patternCall:
                    scope.append(f"P{number}")
                    current.append(f"{''.join(scope)}")
                    scope.pop()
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
                if openBracket:
                    print("Cannot contain a definition inside brackets")
                    raise
                pattern = True
                stack.append(current)
                openPattern = True
                current = []
            elif char == "q":
                pattern = False
                openPattern = False
                previous = stack.pop()
                if currentId in patternDict:
                    print(f"Pattern {currentId} already declared")
                    raise

                patternDict["".join(scope)] = current
                scope.pop()
                currentId = "".join(scope)
                current = previous
                # clears current so patterns can be added to dict instead
            elif char == "(":
                stack.append(current)
                current = []
                openBracket = True
            elif char == ")":
                previous = stack.pop()
                previous.append(current)
                current = previous
                openBracket = False
            else:
                current.append(char)
        keyList = list(patternDict.keys())
        # to solve inconsistent error where dict claimed ot be changing sizes during runtime
        if openBracket or openPattern:
            print("Open parentheses for bracket or pattern found")
            raise SyntaxError
        for item in keyList:
            #try:
                patternDict[item] = self.resolve_brackets(patternDict[item],patternDict)
            #except:
            #    print(f"{item} = Forbidden")
        print(patternDict)
        return current,patternDict

    def resolve_brackets(self,brackets,patterns=dict(),parentalStack = [],scope = []):
        'Called recursively to resolve any characters and patterns'
        out = ""
        for item in brackets:
            if type(item) == list:
                newItem = self.resolve_brackets(item,patterns,scope = scope)
            elif type(item) == int:
                if item:
                    newItem = newItem * (item-1)
                else:
                    out = out.removesuffix(newItem)
                    continue
            elif len(item) > 1:
                identifier = item
                identifier = "".join(scope)+identifier
                try:
                    f"{item} = {patterns[identifier]}"
                except:
                    while True:
                        try:
                            tempScope = identifier.split("P")
                            retry = "P".join(tempScope[:-2] + [tempScope[-1]])
                            print(f"{identifier} missing locally, attempting {retry} (layer up)")
                            identifier = retry
                            if len(retry) < 2:
                                print(f"Could not find key for {item} at any level")
                                raise KeyError
                        except:
                            print(f"Could not find key for {item} at any level")
                            raise KeyError
                        try:
                            f"{item} = {patterns[identifier]}"
                        except:
                            continue
                        break
                newItem = patterns[identifier]
                if type(newItem) != str:
                    scope.append(identifier)
                    # print("".join(scope))
                    # print(patterns)
                    try:
                        patterns[identifier] = self.resolve_brackets(newItem,parentalStack=parentalStack,scope = scope)
                        # print("\t"*(len(parentalStack)+1) + f"{identifier} = {patterns[identifier]}")
                        # try to resolve without patterns (i.e it may not be rescursive)
                    except KeyError as e:
                        try:
                            unsolvedID = e.args[0]
                        except:
                            unsolvedID = identifier
                        # print("\t"*len(parentalStack) + f"Attempting to resolve {unsolvedID} for {parentalStack}")
                        if unsolvedID in parentalStack:
                            parentalStack.append(unsolvedID)
                            print("\t"*len(parentalStack) + f"Recursion detected in following patterns : {'->'.join(parentalStack)}")
                            for item in parentalStack:
                                patterns[item] = "Forbidden"
                            parentalStack = [] 
                        else:
                            parentalStack.append(unsolvedID)
                            patterns[unsolvedID] = self.resolve_brackets(patterns[unsolvedID],patterns,parentalStack,scope = scope)
                            # print(f"\t{unsolvedID} resolved")
                            parentalStack = []
                    newItem = patterns[identifier]
            else:
                newItem = item
            out += str(newItem)

        if "Forbidden" in out:
            raise RecursionError

        return out

    def execute_raw(self, cmds):
        print("execute_raw")
        'Build a path from a string of commands without numbers/patterns'
        path = [(0,0)]
        xPos = 0
        yPos = 0
        direction = [(0 , -1),(1 , 0),(0 ,1),(-1, 0)]
        #              N        E       S       W
        facing = 1
        for term in cmds:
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

        minY = min([coord[1] for coord in path])
        minX = min([coord[0] for coord in path])
        correctedPath = []
        for coord in path:
            if coord not in correctedPath:
                correctedPath.append((coord[0]-minX,coord[1]-minY))
        xRange = max([coord[0] for coord in correctedPath]) + 1
        yRange = max([coord[1] for coord in correctedPath]) + 1
        grid = [[' ']* xRange for i in range(yRange)] # looks weird but is necesseary so that lines are seperate
        for coord in correctedPath:
            x = coord[0]
            y = coord[1]
            grid[y][x] = "*"
        output = []
        for row in grid:
            output.append("".join(row))
            # print("".join(row))
        return "\r\n".join(output)

    def execute(self):
        'joins all other commands to get output string'
        tokens = self.get_tokens()
        commands = self.convert_to_raw(tokens)
        output = self.execute_raw(commands)
        return output




        
scopeTest = """
p1
  p1
    F R
  q
  
  F2 P1 // Refers to "inner" (locally defined) P1 so no infinite recursion results
q

(
  F2 P1 // Refers to "outer" (global) P1 since the
  // global scope can't "see" local P1
)4
/*
  Equivalent to executing the following raw commands:
  FFFFFRFFFFFRFFFFFRFFFFFR
  
*/
"""
scopeTest1 = '''
// The global scope can "see" P1 and P2
p1
  // P1 can see P2, P3 and P4
  p3
    // P3 can see P1, P2 and P4 though invoking
    // P1 will likely result in infinite recursion
    F L
  q
  p4
    // Similar rules apply to P4 as they do in P3
    F P3 P1
    p1
      LLRR
    q
    /*
    can declare a global pattern locally 
    will look at innermost level FIRST then start retreating upwards if
    nothing is found

    This case is an example of calling a pattern that exists globally THEN
    defining something with the same name later on and seeing it be used instead 
    */

  q
  
  F P4
q
p2
  // P2 can "see" P1 and therefore can invoke P1 if it wishes
  F3 R P3 P1
  // Calling P1 should ONLY call p1 as it does not exist inside scope of p2
  // Can declare a seperate p3 as it exists inside its parent scope of P2 
  p3
    FRL
  q
q

(
  P1 P2
)2 // Execute both globally defined patterns twice

// Expected Output is  FFFLLLRRFFFRFRLFFFLLLRRFFFLLLRRFFFRFRLFFFLLLRRFFFLLLRRFFFRFRLFFFLLLRRFFFLLLRRFFFRFRLFFFLLLRR
// P1 = FFFLLLRR
// P2 = FFFRFRLFFFLLLRR
                    
'''
whiteSpaceTest = '''
p3407
  (
    F242 L F L F57 R F15 R
  )
  (
    (
      F L3324 R3 L4 R665 F6
    )79
    (
      F7 F9 L L4 L R2 R R9
    )48
  )9899000
q

(
  P3407 P3407 P3407
)
'''
commentSep = '''
p0
  (/* This is a comment // but that is not a new one!
// this one should not remove the end of the previous one*/
    F2 L
  )2 (
    F2 R
  )2
q

(
  P0
)2
'''
commentTest = 'this is a stray comment not escaped by a double slash or slash followed by asterisk F F F L F F F R F F F L F F F R and lowercase "flr" are not acceptable as commands'
embdeddedDef = '''
p1
        p1
            FLF
        q    
        p2
            FRFP2
            p2
                FFR
            q
        q    
    P1P2
q
p2
    p1 
        FRR
    q
    p2
        RRF
    q
    P2P1
q
P2
'''
Test = RSUProgram(embdeddedDef)
Test.execute()


