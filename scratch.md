- Skolem (terminal 2)
    - re-digest the modified doc
    - try to understand what this means
    - I think I'm not interested in type classes I want to see pairwise equality?
        - I tell some usecases where I want to use this squashing


# Skolemization
- So this was very interesting to think about
- I have a lot of ideas and I want to discuss them
- You told several times that the hashes as an almost collision free way to distinguish two Skolem terms
- For us here the use-case is
    - I want to decide if we seen this information or not before
- This was the role of the hashes 
    - the node can be identified by the record hash
    - if two record hashes are identical due to chance (All sections called `# Appendix`) we distinguished them through the subtree hash (positions)


- Now you told me several times that the actual skolem term is the expression and the hash is an index.
- So I started to think about this 
- My first thought was: you are right!
    - In case of the claude code transcript we can match the trees and check for the same structure
    - In this way we would actually use the terms instead of the hash
- But this is not skolemization
- Because I'm expecting the transformation to be non changing implicitly
- We can't do this, the point of skolemizaiton is that I have the funciton as well
- Now we can save the transfomation that creates the internal blocks form the pandoc and claude code json blocks
    - I talked to an agent and we already found how this can be done in duckdb with SQL
    - This is even more self containing than having a python script saved (the current transformation from json to internal node)
- But then we talked some more about this and I realised we can save the actual terms we are transforming

## Claude Code Transcript
- We have a jsonl file which sits on a disk
- This is an append only log described in detail by this page [Claude Code JSONL transcript format explained](https://claude-dev.tools/docs/jsonl-format)
- Up to this point my main north star was: do not delete anything we are squashing/unifying these later
- Now this was my safeguard against having special solutions for special cases, I wanted to have general solutions
- But we are working on a claude code transcript ingestion which **should** use our knowledge on the file, the grammar and how it is written
- Since this is a guaranteed append only artifact we can absolutely dedup **at ingest time** with 100% certainty by walking the already digested tree.
- If there is no current tree -> ingest
- If there is a current tree -> add the newly appended part (if any) to the end
- This should be tested but I think a session_id is fully identifying a tree, then we can compare by walking it.
- Now the good question is: how early on we should do the dedup?
- Based on this the Claude Code transscript (based on it's properties) doesn't need any hash based comparison at all


### Skolemization here
- We have a jsonl file as raw input
- Here I'm describin skolemization as how can we exactly trace the function and the input (based on an index for example) to actually have the term for indexing

- In a JSONL file we have a JSON document in each line
- These documents can be canonized


---

### Review: TODO - a section container of our own
- The first part of the docs reads if the agent who wrote this wanted to 


---

- It is great that we are at a point where we are actually able to test this
- My notes are currently in dire condition
- The folder we are calling the "note folder" is not the best organised and I'm not sure if everything in that is actually part of the project
- So at least I have to clean up the `notes-repo` folder
    - rename it
    - remove what is not part
    - organise what have to be here


