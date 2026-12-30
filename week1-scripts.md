# Week 1 scripts (Hindi/Hinglish)

One reel per day. Voice: read the Devanagari text in timing_lines (films.json).

## Thu: chmod 777 still denied
Cover: 777 AND STILL PERMISSION DENIED?


*Screen: Still denied*
```
$ ./deploy.sh
Permission denied
```
- **Meera:** Maine file ko 777 diya. Phir bhi permission denied!
- **Parag:** Pehle woh wapas lo. 777 se koi bhi file badal sakta hai.

*Screen: Check the whole path*
```
$ namei -l /opt/app/deploy.sh
```
- **Parag:** Linux raaste ka har folder check karta hai, sirf file nahi.
- **Parag:** namei -l chalao. Ek folder pe execute permission nahi, toh band.
- **Meera:** Saare folder theek hain.

*Screen: Check mount and SELinux*
```
$ findmnt -T /opt/app
$ sudo ausearch -m avc -ts recent
```
- **Parag:** Phir mount dekho. noexec ho toh script seedha nahi chalegi.
- **Parag:** Ab bhi atke ho? SELinux ya AppArmor ke logs dekho.

*Screen: Kisne roka?*
```
folder
noexec
SELinux
```
- **Meera:** Matlab chmod fix tha hi nahi?
- **Parag:** Kaun rok raha hai woh dhoondho, sirf wahi badlo. Save karo. Aapko kisne roka tha?

## Fri: grep part 2
Cover: GREP PART TWO


*Screen: Part 1 recap*
```
grep -i
grep -C 3
zgrep
```
- **Meera:** Pichli baar case ignore, context lines aur zgrep dekha. Aage?

*Screen: Search folders, two words*
```
$ grep -rn 8080 /etc/nginx
$ grep -E 'error|fail' app.log
```
- **Parag:** File pata nahi? grep -rn poora folder search karke line number deta hai.
- **Parag:** Do words ek saath chahiye? -E lagao, beech mein pipe.

*Screen: Hide comments, count*
```
$ grep -vE '^\s*(#|$)' /etc/ssh/sshd_config
$ sudo grep -c 'Failed password' /var/log/auth.log
```
- **Parag:** Config mein comments bhare hain? -v unko hata deta hai.
- **Meera:** Aur kitne failed logins hue?
- **Parag:** -c matching lines gin deta hai. Scroll nahi karna.

*Screen: Aapka flag?*
```
-r
-E
-v
-c
```
- **Parag:** Save karo. Aap roz kaunsa grep flag use karte ho?

## Sat: SSH key, still password
Cover: KEY ADDED, STILL ASKS PASSWORD?


*Screen: Key ignored?*
```
user@server's password:
```
- **Meera:** SSH key add kar di. Phir bhi password maang raha hai!
- **Parag:** Pehle prompt padho. Passphrase maange toh key chal rahi hai.
- **Parag:** Password maange toh server ne key accept nahi ki.

*Screen: See what is offered*
```
$ ssh -v user@server
```
- **Parag:** ssh -v chalao aur dekho kaunsi key offer hui.

*Screen: Fix on the server*
```
$ chmod 700 ~/.ssh
$ chmod 600 ~/.ssh/authorized_keys
$ chmod go-w ~
```
- **Parag:** Phir permissions. .ssh ko 700, authorized_keys ko 600.
- **Meera:** Kar diya. Ab bhi maang raha hai.
- **Parag:** Home folder pe group ya others ko write nahi hona chahiye.

*Screen: Read the reason*
```
$ sudo journalctl -u ssh -n 30
```
- **Parag:** Asli wajah server ke log mein milegi. Wahan dekho.

*Screen: Kya maanga?*
```
passphrase
password
```
- **Parag:** Interview se pehle save karo. Aapse kya maanga, passphrase ya password?

## Mon: port already in use
Cover: PORT ALREADY IN USE?


*Screen: App will not start*
```
Address already in use
```
- **Meera:** App bol raha hai address already in use. Server reboot karun?

*Screen: Who owns port 8080*
```
$ sudo ss -ltnp 'sport = :8080'
```
- **Parag:** Nahi. Pehle dekho port kiske paas hai.
- **Parag:** sudo ke saath ss -ltnp process aur PID dikhata hai.
- **Meera:** Mil gaya. kill -9 maar doon?

*Screen: Stop it safely*
```
$ systemctl status <PID>
$ sudo systemctl stop <name>
$ sudo kill <PID>
```
- **Parag:** Abhi nahi. Pehle check karo ki woh koi service hai kya.
- **Parag:** Service hai toh systemctl se band karo, warna wapas aa sakti hai.
- **Parag:** Pehle sirf kill. kill -9 aakhri step hai.

*Screen: Kisne liya?*
```
nginx
node
java
```
- **Parag:** Save karo. Aapka port kis app ne liya tha?

## Tue: works manually, not in cron
Cover: WORKS BY HAND, FAILS IN CRON?


*Screen: Silent cron job*
```
manual run: OK
cron run: nothing
```
- **Meera:** Script haath se chalti hai. Cron mein kuch nahi hota!

*Screen: Full path and log*
```
$ crontab -e
0 2 * * * /opt/backup.sh >> /tmp/backup.log 2>&1
```
- **Parag:** Cron ko bahut chhota environment milta hai. Uska PATH short hota hai.
- **Parag:** Commands aur files ka poora path likho.
- **Meera:** Error kaise dikhega?
- **Parag:** Output aur errors dono log file mein bhejo.

*Screen: Percent and cron log*
```
date +\%F
$ journalctl -u cron
```
- **Parag:** Aur crontab mein percent sign ko escape karna padta hai.
- **Parag:** Cron ka log bhi dekho, job start hui ya nahi.

*Screen: Kya toota?*
```
PATH
percent
permissions
```
- **Parag:** Save karo. Aapki cron job kyun tooti thi?

## Wed: lost sudo
Cover: SUDO ACCESS GONE?


*Screen: Locked out*
```
user is not in the sudoers file
```
- **Meera:** Maine khud ko sudo group se hata diya. Server gaya?
- **Parag:** Nahi. Par console access chahiye, aur machine fix karne ki permission.

*Screen: Recovery root shell*
```
$ mount -o remount,rw /
$ usermod -aG sudo yourname
$ reboot
```
- **Parag:** Ubuntu mein recovery mode mein reboot karo aur root shell kholo.
- **Parag:** Disk ko read write mein remount karo.
- **Parag:** User ko wapas sudo group mein daalo, phir reboot.
- **Meera:** Aur Red Hat pe?
- **Parag:** Wahan group ka naam wheel hai. Boot ke steps alag hain.

*Screen: Prevent it*
```
usermod -aG, never -G alone
keep a second admin
```
- **Parag:** Aage se usermod mein capital G, small a ke bina mat chalana.

*Screen: Kabhi lock hue?*
```
yes
not yet
```
- **Parag:** Save karo. Kabhi khud ko lock out kiya hai?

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
