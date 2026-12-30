# SysUpdate week 1 scripts

One reel per day. End card: Follow for daily server fixes.

## Thu: chmod 777 still denied
Cover: 777 AND STILL PERMISSION DENIED?


*Screen: Still denied*
```
$ ./deploy.sh
Permission denied
```
- **Meera:** I gave the file 777. Still permission denied!
- **Parag:** Undo that first. 777 lets every user change your file.

*Screen: Check the whole path*
```
$ namei -l /opt/app/deploy.sh
```
- **Parag:** Linux checks every folder in the path, not only the file.
- **Parag:** Run namei dash l. One folder without execute permission blocks you.
- **Meera:** All folders are fine.

*Screen: Check mount and SELinux*
```
$ findmnt -T /opt/app
$ sudo ausearch -m avc -ts recent
```
- **Parag:** Then check the mount. With noexec, scripts will not run directly.
- **Parag:** Still stuck? Check SELinux or AppArmor logs.

*Screen: What blocked you?*
```
folder
noexec
SELinux
```
- **Meera:** So chmod was never the fix?
- **Parag:** Find who is blocking, then change only that. Save this. What blocked you last time?

## Fri: grep part 2
Cover: GREP PART TWO


*Screen: Part 1 recap*
```
grep -i
grep -C 3
zgrep
```
- **Meera:** Last time: ignore case, context lines, and zgrep. What next?

*Screen: Search folders, two words*
```
$ grep -rn 8080 /etc/nginx
$ grep -E 'error|fail' app.log
```
- **Parag:** Don't know which file? grep dash r n searches the folder and gives line numbers.
- **Parag:** Need two words at once? Use dash E with a pipe between them.

*Screen: Hide comments, count*
```
$ grep -vE '^\s*(#|$)' /etc/ssh/sshd_config
$ sudo grep -c 'Failed password' /var/log/auth.log
```
- **Parag:** Config full of comments? Dash v hides them.
- **Meera:** And how many failed logins?
- **Parag:** Dash c counts matching lines. No scrolling.

*Screen: Your daily flag?*
```
-r
-E
-v
-c
```
- **Parag:** Save this. Which grep flag do you use daily?

## Sat: SSH key, still password
Cover: KEY ADDED, STILL ASKS PASSWORD?


*Screen: Key ignored?*
```
user@server's password:
```
- **Meera:** I added my SSH key. It still asks for a password!
- **Parag:** First read the prompt. Passphrase means your key is working.
- **Parag:** Password means the server did not accept the key.

*Screen: See what is offered*
```
$ ssh -v user@server
```
- **Parag:** Run ssh dash v and see which key is offered.

*Screen: Fix on the server*
```
$ chmod 700 ~/.ssh
$ chmod 600 ~/.ssh/authorized_keys
$ chmod go-w ~
```
- **Parag:** Then permissions. Dot ssh needs 700, authorized keys needs 600.
- **Meera:** Done. Still asking.
- **Parag:** Your home folder must not be writable by group or others.

*Screen: Read the reason*
```
$ sudo journalctl -u ssh -n 30
```
- **Parag:** The server log tells the real reason. Check it.

*Screen: Which prompt?*
```
passphrase
password
```
- **Parag:** Save this before your interview. Did yours ask for passphrase or password?

## Mon: port already in use
Cover: PORT ALREADY IN USE?


*Screen: App will not start*
```
Address already in use
```
- **Meera:** My app says address already in use. Reboot the server?

*Screen: Who owns port 8080*
```
$ sudo ss -ltnp 'sport = :8080'
```
- **Parag:** No. Find who owns the port.
- **Parag:** ss dash l t n p shows the process and its PID. Use sudo.
- **Meera:** Found it. Kill dash 9?

*Screen: Stop it safely*
```
$ systemctl status <PID>
$ sudo systemctl stop <name>
$ sudo kill <PID>
```
- **Parag:** Not yet. Check if it belongs to a service.
- **Parag:** If it is a service, stop it with systemctl. Otherwise it may come back.
- **Parag:** Plain kill first. Kill 9 is the last step.

*Screen: Who took it?*
```
nginx
node
java
```
- **Parag:** Save this. Which app took your port?

## Tue: works manually, not in cron
Cover: WORKS BY HAND, FAILS IN CRON?


*Screen: Silent cron job*
```
manual run: OK
cron run: nothing
```
- **Meera:** My script works fine. In cron, nothing happens!

*Screen: Full path and log*
```
$ crontab -e
0 2 * * * /opt/backup.sh >> /tmp/backup.log 2>&1
```
- **Parag:** Cron gets a very small environment. Its PATH is short.
- **Parag:** Use full paths for commands and files.
- **Meera:** How do I see the error?
- **Parag:** Send output and errors to a log file.

*Screen: Percent and cron log*
```
date +\%F
$ journalctl -u cron
```
- **Parag:** Also, a percent sign in crontab must be escaped.
- **Parag:** And check the cron log to see if it even started.

*Screen: What broke it?*
```
PATH
percent
permissions
```
- **Parag:** Save this. What broke your cron job?

## Wed: lost sudo
Cover: SUDO ACCESS GONE?


*Screen: Locked out*
```
user is not in the sudoers file
```
- **Meera:** I removed myself from the sudo group. Is the server finished?
- **Parag:** No. But you need console access, on a machine you are allowed to fix.

*Screen: Recovery root shell*
```
$ mount -o remount,rw /
$ usermod -aG sudo yourname
$ reboot
```
- **Parag:** On Ubuntu, reboot into recovery mode and open the root shell.
- **Parag:** Remount the disk as read write.
- **Parag:** Add your user back to the sudo group, then reboot.
- **Meera:** And on Red Hat?
- **Parag:** The group is called wheel. The boot steps are different.

*Screen: Prevent it*
```
usermod -aG, never -G alone
keep a second admin
```
- **Parag:** Next time, never use usermod capital G without small a.

*Screen: Locked out before?*
```
yes
not yet
```
- **Parag:** Save this. Have you ever locked yourself out?

## Sun: carousel, 9 Linux troubleshooting interview questions
1. Cover: 9 Linux troubleshooting questions freshers get
2. Disk full but du shows less? Deleted file still open: `sudo lsof +L1`
3. No space but df shows free? Inodes: `df -i`
4. Server slow? `uptime`, `top`, check CPU vs I/O wait
5. Service down? `systemctl status`, `journalctl -u NAME`
6. Cannot SSH? Refused vs timed out
7. Port busy? `ss -ltnp`
8. DNS or network? `ping IP`, then `dig name`
9. Out of memory? `free -h`, `journalctl -k | grep -i oom`
10. Permission denied? `namei -l PATH`. Save this, follow for more.

Caption (all reels): first line = the error. Then 3 short steps. "Save for interview."
