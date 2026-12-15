"""The spoken text of episode 11 v2 (the code-along), one entry per scene: (id, text). build.py imports it."""

N = [
    # ---------------------------------------------------------------- cold open, hook, title
    ("cold", "This is AssaultCube, offline. I hold the trigger, and the magazine stays at twenty. My trainer was never told "
             "where the code that takes a round is. It was given six bytes, searched the game's memory for them, and found "
             "exactly one place."),
    ("hook", "By the end of this video, you will have written that search yourself, in Visual Studio, line by line: turn text "
             "into bytes, ask Windows which memory can be read, and search it. And you will know which page of the "
             "documentation told us each step."),
    ("title", "This is Game Hacking from Scratch. Episode eleven: find code by its bytes, from your own program."),

    # ---------------------------------------------------------------- why
    ("moved", "Last time, our trainer patched plus C seven three E F, because we typed that address in. Episode eight showed "
              "why that breaks. Find Me, build one: the sub S S that takes a hit is at plus one zero two A. Build two added one "
              "function, and the same instruction moved to plus one zero eight A."),
    ("bytes", "The address moved. The bytes did not: F three, zero F, five C, C eight, in both builds. So Cheat Engine searched "
              "for the bytes: twenty-three of them, with four wildcards where the code holds a distance that changed."),
    ("jobs", "Cheat Engine did four things for us. Turn the text into bytes. Find the module, and how big it is. Read its memory, without tripping over pages that cannot be read. And search it, keeping only an answer of exactly one. Today, each of them is code we write."),

    # ---------------------------------------------------------------- the project
    ("open", "Episode ten's project, copied to a new folder: a console app, x64, Debug, Unicode. This is where we left it. Find the process, open it with the rights we need, find the module's base, read and write its memory."),
    ("oldline", "And here is what this episode replaces: the target table. Every row holds addresses we typed in by hand: the start of the ammo's pointer chain, and plus C seven three E F for the dec. Today is about the code, so the ammo part goes: the table, walk, and the freeze in the loop. F eight and End stay."),

    # ---------------------------------------------------------------- the table
    ("table", "First, a table. A struct groups what the trainer knows about one program: its file name, its signature as "
              "text, the bytes to write where the signature starts, and how many."),
    ("uint8", "Patch is an array of four U int eight T. That is an unsigned eight-bit integer: exactly one byte, zero to two hundred fifty-five. It comes from the header C S T D I N T, already at the top for U int pointer T."),
    ("rows", "The table is an array of that struct, one row per program. Find Me gets episode eight's twenty-three bytes, and four NOPs over its sub S S. The game gets the six bytes, and two NOPs over the dec. The braces inside a row fill its patch array, and the last number is how many of those bytes count."),

    ("argv", "W main already takes the command line. Instead of choosing between two constants, this loop goes through the table, each row by reference, so nothing is copied, and keeps a pointer to the row whose name matches the first word. No row matches: say so, and stop. From here on, C arrow E X E reads a field of that row through the pointer."),
    ("usage", "The usage line names Find Me now, and a signature in quotes. Until the scan is written, code is zero: one line holds its place, with the original bytes next to it. F eight checks code instead of the old test, writes the row's patch, and End puts back original, which the scan will fill in."),
    ("run0", "Build, and run it from a terminal in the output folder, X sixty-four, Debug. No arguments: how to use it. A program the table does not know: no signature for it. The trainer knows which signature it is looking for."),

    # ---------------------------------------------------------------- job 1: parse
    ("parsecard", "Now the signature is text, and memory holds bytes. Every word of two hex digits becomes one byte. Two "
                  "question marks become a zero, as a placeholder. And a mask remembers which bytes count: x, this byte must "
                  "match; question mark, any byte matches here."),
    ("parsehead", "Parse signature takes the text as a const reference: read, never copied, never changed. It fills two things that belong to the caller: a vector of bytes, and the mask, a string. Their ampersands make them references too, so the function writes straight into the caller's variables, and returns true or false. I is a size T: the standard library's type for sizes and positions, unsigned, as wide as a pointer."),
    ("vector", "Why a vector, and not an array? An array's size is fixed when you compile. How many bytes a signature has, we "
               "only know once we have read it. A vector grows while the program runs: push back adds a value at the end, "
               "and size says how many it holds."),
    ("split", "The loop walks the text with an index, I. A space: skip it. Anything else starts a word. Find looks for the "
              "next space from I: that is where the word ends. If there is none, find returns N pos, and the word runs to the "
              "end. Sub S T R cuts the word out."),
    ("wild", "Two question marks: push a zero as a placeholder, add a question mark to the mask, and continue. Continue jumps straight to the next word, and skips everything below it."),
    ("stoulcode", "Anything else should be one byte, in hex. S T D stoul turns text into a number. Let's read its page "
                  "before we trust it."),
    ("stouldoc", "This is cppreference, the reference for the C plus plus standard library. Stoul takes the string, a "
                 "pointer where it stores how many characters it used, and the base. In base sixteen, C eight is two "
                 "hundred."),
    ("stoulexc", "And its Exceptions: invalid argument, if no conversion could be performed. A word like Z Z has no hex digit "
                 "at all, and stoul would throw. So the call sits in a try block, and catch with three dots catches any "
                 "exception: then used stays zero."),
    ("stoulcheck", "If the word is not exactly two characters, or stoul did not use both, it is not a byte. Two bars mean or: either one is enough. And once the left side is true, the right side is never evaluated. Say which word: C underscore S T R hands printf the text as a plain W char pointer. Return false. Otherwise, push the value, cast to U int eight T, and an x. After the loop: true, if at least one byte came out of the text."),

    ("builderr", "Build. It fails. Open the Output window and read the first error the compiler printed: wstring is not a "
                 "member of S T D. The others follow from that one."),
    ("strdoc", "The compiler has not been told what S T D wstring is. It lives in a header we never included. Which one? "
               "Every cppreference page says it at the top. For basic string, and its wstring: defined in header string."),
    ("vecdoc", "And the vector page: defined in header vector. It also says the elements are stored contiguously: one block "
               "of memory, like an array. That will matter in a minute."),
    ("includes", "So two includes, each with a comment that says what it gives us: string, for the strings and for stoul; vector, for the vector. Build again. This time: zero errors, and one project succeeded."),

    ("useparse", "Now use it in main. A second word on the command line is your own signature: then we only scan, and patch nothing. The question mark and colon picks one of two values: that word if it is there, the row's signature if not. Then print every byte with percent zero two X, two hex digits, and the mask; percent Z U prints a size T."),

    ("run1", "Trainer findme dot E X E: twenty-three bytes. The four wildcards came out as zeros, and the mask ends in four "
             "question marks. Find Me is not running yet, so it stops there."),
    ("run1b", "Now three mistakes on purpose. Zero G: stoul read the zero, stopped at G, used was one: not a byte. Z Z: stoul "
              "threw, and catch kept the program alive. And four digits without a space: not a byte either."),

    # ---------------------------------------------------------------- job 2: base and size
    ("modentry", "Next: where to search. Episode nine read mod base addr from this structure, module entry thirty-two W. Two rows below it: mod base size. The size of the module, in bytes."),
    ("sizecode", "Module base gets a third parameter: a pointer to a D WORD, where it stores the size. That is how Windows "
                 "functions hand back a second answer: the documentation marks such a parameter out. The caller passes the "
                 "address of its own variable, with an ampersand."),
    ("run2", "Start Find Me, build one, and run the trainer. Find Me is loaded at this address, and its module spans two B "
             "thousand bytes. Your base will be a different number. The size is written in the file itself."),

    # ---------------------------------------------------------------- job 3: read
    ("readidea", "So, read all of it in one call? Episode two showed memory as regions, each with its own state and "
                 "protection, and our module is not alone in the address space. Watch what happens if we ask for one page "
                 "more than the module."),
    ("readcode", "A vector of size plus one thousand hex bytes: a page is four K. This time we call Read Process Memory ourselves, not our read function, because we want its last parameter: got receives how many bytes really arrived."),
    ("readrun", "Read Process Memory failed: error two nine nine, only part of the request was completed. And got says two B "
                "thousand. Every byte of the module arrived. The page after it did not."),
    ("rpmdoc", "Read Process Memory's page says why, under Return value: the function fails if the requested read operation "
               "crosses into an area of the process that is inaccessible. And its last parameter is marked out: the number "
               "of bytes transferred. That is our got."),
    ("vqsyntax", "So what is that page? Windows can tell us. Search Microsoft Learn for Virtual Query Ex, and open the function's page. Syntax first. The process handle. An address. An out pointer to a memory basic information, which it fills in. And that structure's size."),
    ("vqparams", "The handle must have been opened with process query information: one more right for our Open Process. The "
                 "address is rounded down to the start of its page."),
    ("vqreturn", "Return value: the number of bytes it wrote into our structure. Zero means it failed, and Get Last Error "
                 "says why. So our code checks for zero."),
    ("vqremarks", "Remarks: it describes a region, consecutive pages that share the same state and the same protection, "
                  "starting at our address. And it returns how big that region is."),
    ("vqreq", "Requirements: header memory A P I dot H, include windows dot H, which we have. Library, onecore dot lib. A "
              "default project links kernel thirty-two dot lib, which has it too, so there is nothing to add."),
    ("mbidoc", "The structure has its own page. Base address, where the region starts. Region size, in bytes. State: "
               "committed, free, or reserved. And Protect, one of the memory protection constants."),
    ("querycode", "In code: the right goes into Open Process, with the four from episode ten. One memory basic information, "
                  "equals braces, so every field starts at zero. Ask about the address right after the module, base plus "
                  "size, check for zero, and print the state."),
    ("queryrun", "State ten thousand. The State table says it: mem free, zero x one zero thousand. Free pages, not accessible "
                 "to the calling process. Our read crossed into them, and failed."),
    ("rule", "So the rule for the scanner: never read memory you have not asked about. Ask Virtual Query Ex where each region "
             "ends, read only the regions that can be read, and each one in a single call."),

    # ---------------------------------------------------------------- the region walk
    ("delexp", "The experiment has done its job: out with it."),
    ("scanhead", "Scan takes the handle, a start and an end, and the parsed signature, and returns a vector of addresses. Each "
                 "is a U int pointer T, like the base in episode nine: as wide as a pointer, so a sixty-four bit address fits."),
    ("scanloop", "Addr starts at start. As long as it is below end: a fresh memory basic information, all zero, and ask Virtual Query Ex about addr. Zero means it failed: say why, and stop the walk."),

    ("regionend", "The region ends at its base address plus its region size. Base address is a pointer, so we turn it into "
                  "a number first. If the region runs past our end, cut it there. Print where it starts, its size, its state "
                  "and protection, and jump to its end."),
    ("scancall", "In main, call scan from base to base plus size. Build, and run."),
    ("regionrun", "Five regions, from the module's start to its end. All of them state one thousand: mem commit, committed "
                  "pages. Protection two, twenty, two, four, two."),
    ("protdoc", "The memory protection constants page. Two is page read only. Twenty is page execute read: the code. Four is "
                "page read write. And two to watch for: page no access disables all access, and page guard turns any access "
                "into an alarm. Those, we must not read."),

    # ---------------------------------------------------------------- job 4: search
    ("readable", "Now the search. A region is readable if it is committed, and its protection has neither the no access nor the guard flag. Two ampersands, as in episode ten: both must be true, so the protection of a region that is not committed is never checked. The single ampersand compares bits. Not readable: say skipped, and jump to the next region."),
    ("buf", "A readable region gets a vector of exactly its size, and our read function from episode nine fills it, through buf dot data. If that fails, read has already said why: go on with the next region."),
    ("bufwhy", "A vector again, because the size is known only while the program runs. The game's code region is one two "
               "four thousand hex bytes, over a megabyte: more than the whole one megabyte stack a program from Visual "
               "Studio gets by default. A vector keeps its elements on the heap."),
    ("loops", "Then two loops. The outer one: every position I in the buffer where the signature could start, as long as all "
              "of it fits. The inner one: every byte K of the signature."),
    ("loopcard", "Where the mask says x and the bytes differ, this position is out: match becomes false, and break leaves "
                 "the inner loop. A question mark is never compared."),
    ("pushfound", "If every byte passed, it is a match. Its address in the other program is the region's start plus I: push "
                  "it into found. And the region's line says how many it gave."),
    ("listcode", "In main: keep what scan returns, in found. Print the first eight, each as an offset from the base, and if there are more, how many more."),
    ("runshort", "Find Me, build one, with a short signature of my own: four bytes and two wildcards. Two results: plus one "
                 "zero two A, and plus one zero seven A. Find Me's answer mode says what the second one is: the sub S S of "
                 "sprint, which subtracts the same way."),
    ("runfull", "With episode eight's full signature: one result. Plus one zero two A, in the execute read region, exactly "
                "where Find Me's answer says hit's sub S S is."),

    # ---------------------------------------------------------------- exactly one, then patch
    ("onecode", "Episode eight's rule: exactly one. Zero means the code has changed. Two or more means the signature is not "
                "unique, and we cannot know which one is right. Anything but one: print why, close the handle, patch nothing."),
    ("onecode2", "The one result is the address. In scan only mode we stop here. The placeholder goes, and the original bytes are read from the address we found, to put back on End. F eight no longer needs to check code: if we got this far, the scan found it."),
    ("wcode", "Write code from episode ten wrote exactly two bytes. Now it takes n, the size from the row: four for Find Me, two for the game. Every two in it becomes n, now holds up to four bytes, and the last print goes over all of them. The three calls in the loop pass c arrow size."),
    ("fb1", "Build, and back to Find Me, build one. Exactly one, at plus one zero two A. F eight writes four NOPs. I press H, "
            "twice: hits taken goes up, and the health stays at one hundred."),
    ("fb1e", "End puts F three, zero F, five C, C eight back, and reads them back. One more H: seventy-five."),
    ("fb2", "Now the update: build two. The same trainer dot E X E, not rebuilt. Exactly one again, this time at plus one "
            "zero eight A. F eight, then H, and H again: the health stays at one hundred."),
    ("fb2e", "End: the original bytes are back, and the next hit costs twenty-five again."),

    # ---------------------------------------------------------------- the game
    ("gtwo", "Now the game. First, only F F zero eight: the dec at the address in E A X. Fifty-three results: forty-four in "
             "the code region, nine in the last read only one, none in the read write region. Nothing is patched."),
    ("gwhy", "Cheat Engine found fifty-three in episode eight too. Fifty-three places in the game hold these two bytes, and "
             "only one of them is the dec we want. Two bytes are not a signature."),
    ("gscan", "All six bytes. The game's module is one B nine thousand bytes, in five regions: the header, then the sections, "
              "with two read only neighbours sharing one region. One result: plus C seven three E F, the address we typed in "
              "last time."),
    ("gpatch", "F eight. I hold the trigger: the gun fires, and the magazine stays at twenty. The scan found the place, and "
               "two NOPs did the rest."),
    ("gend", "End: F F zero eight is back. I fire again, and this time the magazine counts down. The trainer said bye, and "
             "the game is as it was."),

    # ---------------------------------------------------------------- wrap up
    ("noaddr", "Look at the table now. There is no address in it, only what the code looks like and what to write there. If "
               "an update moves the code, the scan finds it in its new place. If the bytes themselves change, it finds "
               "zero, and touches nothing."),
    ("recap", "How to do this yourself. Search the function's name on Microsoft Learn. Read the syntax: which parameters go in, "
              "which come out. Read the return value: what failure looks like, then call Get Last Error. Read the Remarks."),
    ("recap2", "Find the header and the library under Requirements. For the standard library, cppreference names the header at "
               "the top of every page. Read the first compiler error first. And never read memory you have not asked about."),
    ("practice", "Your practice, in three levels. One: close this video, start an empty project, and write the scanner again, "
                 "with only the docs open. The lab file in the description is the answer key, not the starting point."),
    ("practice2", "Two: scan the whole process, not only the module. Where does an application's memory start and end? "
                  "Find Get System Info on Microsoft Learn, and read its structure. My answer is in the solutions folder."),
    ("practice3", "Three: in Find Me, find a signature for the sub S S of sprint that gives exactly one result in build one "
                  "and in build two. Pass it as the second word, and the trainer only scans. Find Me's answer mode tells "
                  "you if you found the right place."),
    ("next", "Next time: this trainer puts the bytes back only on End. Close its window, and the patch stays. Episode twelve: "
             "a trainer worth keeping. Which byte of a signature would you turn into a wildcard first, and why? Tell me in "
             "the comments."),
]
