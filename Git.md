Merge conflict syntax:
``` git
# policies/acl_guest_iosxe.cfg
ip access-list extended GUEST_INTERNET
 10 permit tcp any any eq www
<<<<<<< HEAD
=======
 20 deny tcp any any eq 443
 30 permit icmp any any echo-reply
>>>>>>> feature/acl-fix
```
* `<<<<<<< HEAD` marks the start of the current version
* `=======` separates two conflicting versions
* `>>>>>>> feature/acl-fix` ends with the other side, shows the incoming branch name and commit

Merge commit has 2 parents:
* `HEAD^` (or `HEAD^1`) - first parent (`main` - where we are merging **into**)
* `HEAD^2` - second parent (`feature` - where we are merging **from**)

What is `origin`?
``` sh
git remote set-url origin git@gitlab.example.com:yourusername/your-repo.git
```
* "Nickname" for a remote
* Can do: `git push origin main` (`main` is the name of the remote branch)
* May have multiple nicknames

Local and remote branches linking:
```
git push -u origin main
```
`-u` - "--set-upstream", links current branch with the remote branch. Can do simply  `git push` after that.
When cloning a repo, it links automatically.

Git pull:
`git pull` = `git fetch` + `git merge`

* `git pull origin main` - normal pull, local and remote commits are merged, **merge commit** is added
* `git pull --rebase origin main` - lifts up local commits, updates local base to the latest remote commit, put local commits on to[]

Stash:
* `git stash`
* `git stash pop`
* `git stash list`

Git reflog `git reflog`:
* records every HEAD movement (commits, checkouts, resets, rebases, merges)
* allows to recover lost commits - shows commit hash or deleted commit
* local only
* records are pruned, usually after 30-90 days
# Branches
Change branch:
``` sh
git switch feature_branch
git checkout feature_branch
```
Create new branch:
``` sh
git switch -c new_branch
git checkout -b new_branch
```
Delete branch:
``` sh
git branch -d branch_to_delete
```
Prune stale references to deleted branch(es):
``` sh
git fetch --prune
```
# Change rollback

`git reset <commit>` - fixes local history. Moves the branch pointer backward. 
Reference commit: 
* SHA id, 
* branch name, tag name,
* `HEAD`: `HEAD~3` - three commits back

Modes:
* `--soft`  - go to the indicated commit but keep all changes made after this commit in the working tree. Also keep whatever was staged, staged. You can recommit after adjustments.
* `--hard` - go to the indicated commit and reset the working tree to it's state. So there is nothing to stage at this point.
* `--mixed` (default) - staging area is wiped, working tree is preserved.

`git revert <commit>` - creates a new commit that reverts a specific commit from the history. The history is kept intact => safe.

`git restore <filename>` - revert only changes of a single file. The changes are only reflected in the working tree. You can commit them afterwards.
`--source=HEAD~1` - from one commit back.

Use:
* `git revert` - on shared branches
* `git reset` - for local cleanup
* `git restore` - for a specific file

`git checkout -- <file_name>` - ==DANGER==  discard uncommitted changes to a file and restore last committed version