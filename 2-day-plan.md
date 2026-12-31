# 2-day plan (1-2 Jan 2027)

One reel a day, nothing else in the feed. Post around 10 AM IST: 14 of 24 reels posted 8 AM-12 noon passed 1,000 plays, the best slot so far.
Target: more than 1,000 plays in 48 hours (normal reel: 464).

## Fri 1 Jan: `out/9/reel.mp4` (Root + GRUB password dono gaye?)
Follow-up to the 74k reel. Several people asked there what happens if GRUB is locked.

Caption:
```
Root password aur GRUB password, dono bhool gaye? Reinstall mat karo.

RHEL 9 root password reset without GRUB:
1. Install ISO se boot karo
2. Troubleshooting > Rescue > 1) Continue
3. chroot /mnt/sysroot
4. passwd root
5. grub2-setpassword
6. touch /.autorelabel, phir exit aur reboot

chroot se pehle passwd mat chalana, warna ISO ka password badlega.
Disk encrypted hai toh LUKS passphrase chahiye. Sirf apne servers par karo.

Tumhare server ki disk encrypted hai? YES ya NO likho.

#rhel #linux #sysadmin #redhat #rhcsa
```
Pinned comment: `Kisi ne pucha tha: GRUB password bhi bhool gaye toh? Yeh raha jawab. Next: password reset ke baad bhi login fail kyun hota hai.`
Story: poll "GRUB password lagaya hai?" YES / NO.

## Sat 2 Jan: `out/10/reel.mp4` (Sahi password, login incorrect?)
Caption:
```
Root password reset kiya, phir bhi "Login incorrect"? Password galat nahi hai.

rd.break mein SELinux load nahi hota. Wahan passwd chalane se /etc/shadow ka label kho jata hai, aur login ruk jata hai.

Fix:
1. rd.break se dobara boot karo
2. mount -o remount,rw /sysroot
3. chroot /sysroot
4. touch /.autorelabel
5. exit, exit

Relabel mein time lagta hai. Beech mein power off mat karna.
RHEL 9.0 mein rd.break ki problem report hui hai, 9.1+ use karo.

Gusse mein SELinux disable kiya hai kabhi? YES ya NO likho.

#rhel #selinux #linux #sysadmin #rhcsa
```
Pinned comment: `Part 1 mein GRUB password bhi reset kiya tha, profile par dekho.`
Story: share the guard scene, poll "SELinux: ON / OFF?"

## Both days
- Reply to every comment in the first hour. Corrections are welcome: the 74k reel got 35 comments, many of them arguing.
- Pause the Ansible series and news posts for these two days, so the result is readable.
- After 48 hours note plays, likes, shares, saves and average watch time. If watch time falls at one spot in both reels, that spot is the next fix.
