# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.we have the ui,chat,and gemini api key to get answers from google gemini server.handle() fn handles all redirections including error throwing.i buillt get_my_expense_claims tool on the server which lists the claims data(all columns).i build guard and agent where guard runs first only the it goes to agent if not refused.it has test scenarios,records and a github workflow,where recordings make no use of tokens as it is used as replay.

2.the rule ids should match the existing ids and also the scoring based on cosine similarity rule is listed.scenarios.yaml already has answers of the tested question so its directly compared from there in O(1) time and no cost.

3.the model is not allowed to take any messages and it finds the asker from the sesssion's metadata.agent cant see other employees data and cannot loop more than 4 times.agent cannot decide whether a claim is approved, refused, or sent to the manager that decision is made by decide_claim().the agent must not approve any claims on its own where any rule isnt followed.

4.when something fails,it retries atmost 3 time with exponentially increasing wait time.

5.our asked message,system instructions and api key goes to the model.the metadata from context goes to the model,it has the info of the asker as id and not as a message content showing the id.

6.it depends on vector dbs and lists answers of top k matches and highlights and citation of top k rules are shown.used user message, model reply, tool results, model reply etc .uses a set or dictionary of tuples like (normalized_vendor, date).i used HMAC-SHA256 for signing approval so that no one should be able to change links for getting their claims approved using others' approvable claim's link.

7.every answers costs tokens depending on the processing needed for the input.it doesnt cost any tokens as its not an AI call,it is just using pure python code.The eval report shows $0.0090 for our 14 cases,its median latency is 3.73 seconds(when the answers were recorded),but replaying them on GitHub has 0 cost.

8.module 1:i built requirements,exec plan,code and testing etc.i build it with the help of kiro.
module 2:i built 3 functions split_into_rules(),search() and found_rule_ids().
module 3a:built get_my_expense_claims() keeping in mind the rules using kiro.
module 3b:built guard.refusal_for() and agent.answer().
module 4:built decide_claim() in claim_rules.py which checks 3 rules(meal limit,30 day deadline and duplicate claim) befor approving.
module 5:built four functions in links.py namely sign,make_token,check_token and record_decision.this ensures the three key guarantees(changed links refused, expired links refused, second click ignored).
module 6:added two test cases to scenarios.yaml : 
            1.a normal receipt that gets auto-approved
            2.a malicious one that goes to the manager.