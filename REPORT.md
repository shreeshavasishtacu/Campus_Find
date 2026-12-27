# CampusFind: Technical Report

**SSV, Reg. No. 24UG00377.** Data Structures and Algorithms Mini-Project, V Semester B.Tech., Chanakya University, 2026-27.

- **Repository:** https://github.com/shreeshavasishtacu/Campus_Find
- **Live application:** Pending Render deployment

## Scattered lost and found reports make recovery difficult

Students and staff lose ID cards, books, keys and electronics on campus, and the reports are spread across chat groups and notice boards [1]. CampusFind keeps these reports in one web application. Users report lost or found items, search and sort them, see suggested matches and submit claims. A reviewer approves a claim before an item is marked as returned.

## The design keeps data structures in memory and SQLite on disk

The application uses Python, Flask [2] and SQLite [3], with HTML and CSS pages. `dsa.py` holds the data structures and algorithms, `db.py` handles storage and `app.py` defines the routes. At startup, records are loaded into the in-memory structures. Each change updates both the structures and the database. A single server worker is used so that only one copy of the queue, stack and indexes exists.

## Each feature maps to one data structure or algorithm

The structures are written from scratch, following standard definitions [4].

| Requirement | Structure or algorithm | How it is used |
|---|---|---|
| F1 records | Linked list with tail pointer | Holds active records |
| F2 search | Linear search, hash table | Substring search by name or category; lookup by ID or exact name |
| F3 sorting | Bubble sort, insertion sort | Orders by name or date without changing the input |
| F4 matching | Hash table of linked lists | Found items indexed by category |
| F5 claims | Queue | Oldest pending claim is reviewed first |
| F6 undo | Stack | Most recent deletion is restored first |
| F7 performance | Timer and comparison counts | Shown on the performance page |

The hash table computes a polynomial hash with multiplier 31 and resolves collisions by chaining. It starts with 17 buckets and grows to twice the size plus one when the entries reach twice the bucket count. Search and sort results are returned as Python lists, while the active records stay in the linked list. No built-in dictionary, set, deque or sort function performs the assessed work.

## Matching ranks candidates with visible rules

For a lost item, only open found items in the same category are considered. A candidate scores 3 points for each shared word in the name, 2 points for the same location and 1 point if it was found 0 to 7 days after the loss. Candidates with a score above zero are ranked by insertion sort and shown with their reasons. A suggestion is not proof of ownership.

## Complexity follows from the structure chosen

| Operation | Time | Extra space |
|---|---|---|
| Linked list append | O(1) | O(1) |
| Linked list removal | O(n) | O(1) |
| Hash table lookup | O(1) average, O(n) worst | O(1) |
| Stack push and pop | O(1) | O(1) per item |
| Queue enqueue and dequeue | O(1) | O(1) per item |
| Linear search | O(n) comparisons | O(k) for k matches |
| Bubble sort | O(n) best, O(n²) worst | O(n) copy |
| Insertion sort | O(n) best, O(n²) worst | O(n) copy |

## Measurements agree with the expected growth

Times below were measured once on a Linux test machine with Python 3.12.3. They vary between runs and hosts, while comparison counts are fixed for the same input.

| n | Linear search ms (comparisons) | Hash lookup ms | Bubble sort ms (comparisons) | Insertion sort ms (comparisons) |
|---:|---:|---:|---:|---:|
| 50 | 0.0173 (50) | 0.0024 | 0.1457 (1215) | 0.0708 (655) |
| 100 | 0.0425 (100) | 0.0033 | 0.5771 (4895) | 0.2619 (2602) |
| 500 | 0.1128 (500) | 0.0022 | 15.0369 (124189) | 6.7777 (62390) |

Linear search makes exactly `n` comparisons for a missing term, as O(n) predicts. Hash lookup time shows no growth with `n`, which is consistent with O(1) average access. From `n = 100` to `n = 500`, bubble sort comparisons rise about 25 times, matching the factor expected from O(n²). Insertion sort needs about half as many comparisons as bubble sort on the same input and runs about twice as fast, although both share the same worst-case class.

## Automated tests cover the edge cases

The data set has 60 synthetic records with repeated names, one record with no possible match and three pending claims, two of them on the same item. All nine tests in `tests.py` passed.

| Input | Expected | Actual |
|---|---|---|
| Pop empty stack, dequeue empty queue | No value returned | As expected |
| Look up a missing hash key | No value returned | As expected |
| Two keys in a one-bucket table | Both retrievable | As expected |
| Sort [3, 1, 2, 1] with both sorts | [1, 1, 2, 3] | As expected |
| Search for "zzz" | No records found | As expected |
| Match the Violin record | No match | As expected |
| Delete without sign-in | Request refused (403) | As expected |
| Delete records 3 and 4, then undo twice | 4 restored first, then 3 | As expected |
| Approve two claims on one item | First approved, second rejected | As expected |

## Screenshots show the main screens

![Figure 1. Item list with search and sort.](screenshots/1-items.png)
*Figure 1. Item list with search and sort.*

![Figure 2. Report form.](screenshots/2-report.png)
*Figure 2. Report form.*

![Figure 3. Match suggestions with reasons.](screenshots/4-matches.png)
*Figure 3. Match suggestions with reasons.*

![Figure 4. Claim review queue.](screenshots/6-claims.png)
*Figure 4. Claim review queue.*

![Figure 5. Performance page.](screenshots/5-performance.png)
*Figure 5. Performance page.*

## Limitations mainly concern storage and access control

- On Render's free tier the SQLite file is lost on restart, and the application reseeds sample data.
- One shared reviewer password protects editing, deletion and claim review, with no limit on attempts.
- The in-memory structures assume a single server worker.
- Indexes are searched only by exact key, so partial text search remains linear.

## Methodology: build in layers, then test and measure

The data structures were separated from storage and web routes. Behaviour was checked with automated tests, and performance was measured at 50, 100 and 500 records.

## References

1. Chanakya University, "CampusFind: Project Problem Statement," DSA Mini-Project, 2026.
2. Pallets, "Flask Documentation." [Online]. Available: https://flask.palletsprojects.com
3. SQLite, "SQLite Documentation." [Online]. Available: https://sqlite.org/docs.html
4. T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein, *Introduction to Algorithms*, 4th ed. Cambridge, MA, USA: MIT Press, 2022.
