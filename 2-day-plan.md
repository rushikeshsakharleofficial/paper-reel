# 2-day plan (1-2 Jan 2027)

One reel a day, nothing else in the feed. Post around 10 AM IST: 14 of 24 reels posted 8 AM-12 noon passed 1,000 plays, the best slot so far.
Target: more than 1,000 plays in 48 hours (normal reel: 464).

## Fri 1 Jan: `out/9/reel.mp4` (Root + GRUB password dono gaye?)
Follow-up to the 74k reel. Several people asked there what happens if GRUB is locked.

Caption:
```
Root password bhool gaye, aur GRUB bhi locked? Server format mat karna. Install ISO se 6 step mein wapas.

RHCSA wala rd.break yahan kaam nahi karega, kyunki GRUB edit karne ka password hi nahi hai. Isliye rescue mode:

1. RHEL 9 install ISO se boot karo
2. Troubleshooting > Rescue a Red Hat Enterprise Linux system > 1) Continue
3. chroot /mnt/sysroot
4. passwd root
5. grub2-setpassword
6. touch /.autorelabel, phir exit aur reboot

Sabse common galti: chroot se pehle passwd chalana. Password ISO ka badlega, server ka nahi.

Console ya VM access chahiye, SSH se nahi hoga. Disk encrypted hai toh LUKS passphrase bhi lagega. Sirf apne servers par karo.

Us dost ko bhejo jo password bhoolte hi server format kar deta hai 😅

#linux #rhel #rhcsa #sysadmin #redhat
```
Pinned comment: `Tumhare server ki disk encrypted hai? YES ya NO likho. Kal ka reel: password sahi, phir bhi "Login incorrect" 👀`
Story: poll "GRUB password lagaya hai?" YES / NO.

## Sat 2 Jan: `out/10/reel.mp4` (Sahi password, login incorrect?)
Caption:
```
Root password reset kiya, phir bhi "Login incorrect"? Password sahi hai. Ek khaali file server bachayegi.

Kya hua: rd.break mein SELinux load nahi hota. Wahan passwd chalaya, toh /etc/shadow ka label kho gaya. Isliye sahi password par bhi login ruk gaya.

SELinux login fix (RHEL 9):
1. rd.break se dobara boot karo
2. mount -o remount,rw /sysroot
3. chroot /sysroot
4. touch /.autorelabel
5. exit, exit, phir wait

Relabel 42% par atka lage, tab bhi power off mat karna. Badi disk par time lagta hai.

SELinux off karna fix nahi hai. Guard ko nahi hatana, ID card banwana hai.

Note: RHEL 9.0 mein rd.break ki problem report hui hai.

Us dost ko bhejo jo har problem mein pehle setenforce 0 maarta hai 😅

#linux #selinux #rhel #rhcsa #sysadmin
```
Pinned comment: `Sach batao, gusse mein SELinux disable kiya hai kabhi? YES ya NO 😅 Part 1 (GRUB password bhi bhool gaye) profile par hai.`
Story: share the guard scene, poll "SELinux: ON / OFF?"

## Both days
- Reply to every comment in the first hour. Corrections are welcome: the 74k reel got 35 comments, many of them arguing.
- Pause the Ansible series and news posts for these two days, so the result is readable.
- After 48 hours note plays, likes, shares, saves and average watch time. If watch time falls at one spot in both reels, that spot is the next fix.
