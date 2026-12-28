# UplinkFPSMacropad
This is a massive PCB and cadded thing I have made as a one-handed keyboard for people who play FPS games and it's only been tested and made for Fortnite but you can remap the keys for most games I think. First, I made a program where I can track the keys I pressed during 5 games of Fortnite and which ones I pressed simultaneously after realizing that while making the schematics, the provided microcontroller didn't have enough pins for all the keys to be able to press at once. After that, I got the keys and mapped all the data with AI to decide what keys were necessary after thinking about how I used them. Next, I measured how big my fingers were which was really interesting and weird to do to figure out how far apart the keys need to be for me. This is a pretty ergonomic keyboard made for me and I printed out a test paper that AI made so I can see where all the keys were and made some changes and also came up with the idea to add a joystick module I have to this for my thumb and that way eventually as I get more comfortable I will be able to replace WASD with the thumb joystick and by the way before I forget, I want to secure the joystick with zip ties so I didn't include that in the cad. After that, I made the PCB and I fully routed and made it, but AI helped me get the exact coordinates to place the keys at to map the paper's placement. Then, I finished up the pcb, routed it, added the fills, and made it pretty good and added some silkscreen art including the Fortnite logo. After that, I cadded it based off of one handed keyboards I had seen before and off my memory and then I had AI make the firmware for it as I saw on the slack somewhere you were allowed to. Thank you for reading this and I can't wait to go to Uplink! It will be my first Hackathon ever. Also, a name change occurred between the schematics and the PCB because I came up with the name then and my new computer has been duplicating files weirdly so I changed the name for one but then I added it back. It's really confusing, but by seeing the files you will get what I mean. Also, in the CAD section I added a wrong 3mf file so I could see how it would be that AI made and I got confused so that's my bad so ignore it and before I was planning to make it a sideways keyboard like how those ergonomic mouses are like towers so I was trying to make it like that at first so that's why it's called DropLab-Side but I realized that the price and kit is limiting me so I switched to a normal kind of flat one handed keyboard. Also, this is definitely not a full keyboard, it's been solely tested on whatever keys I pressed on Fortnite but from what I can tell, I think it will work for most FPS games. I have a fancier and better written BOM as BOM.csv but for now here is a fast BOM: 


BOM:
Part | Quantity | Ref | Source
The pcb | 1 | DropPad-Side | JLC PCB or wherever I can find it for a good price
XIAO RP2040 the one that's in the kit | 1 | U1 | Kit
MX switch | 16 | SW1-SW16 | Kit
DSA 1u keycap or whatever's in the kit as a keycap | 16 | SW1-SW16 | Kit
1N4148 diode | 20 | D1-20 | Kit
EC11E encoder with the push switch | 2 | E1 and E2 | Kit
SK6812 reverse mount | 8 | D21-D28 | Kit
0.91 inch OLED that's in the kit | 1 | J1 | Kit
1x4 vertical female socket | 1 | J1 | I gotchu/ I'll provide it
1x5 vertical female socket | 1 | J2 | I gotchu/ I'll provide it
Joystick I have | 1 | J2 | I gotchu and it is it's own module that plugs in to the 1x5 socket
Jumper wire for the touchpoint for the led | 1 | TP1 | I gotchu
Zip ties for joystick or some other mounting mechanism most likely not 3d printed | 2 | I gotchu
Case with rest aka droplabcase | 1 | droplabcase.stl | 3d printed
Cover for the pcb | 1 | droplabcoverreal.stl | 3d printed 
Encoder knobs for coolness and making it easier for me to use them in high intensity situations | 2 | encoderinserts.stl (encoder inserts is a pair of 2 alr so technically 1) | 3d printed
M3x16 screws | 4 | H1-h4 | kit



<img width="876" height="692" alt="droppadpcb" src="https://github.com/user-attachments/assets/51b1839a-fcb9-4454-b057-a317c6ba5f06" />

<img width="1255" height="492" alt="droppadsch" src="https://github.com/user-attachments/assets/85a2137b-7ca2-4099-bba0-1d25c62691a1" />

<img width="582" height="557" alt="droppadduringcad" src="https://github.com/user-attachments/assets/fa528439-2d72-4c2f-811f-e84e3f3f2df5" />

<img width="1146" height="657" alt="droppadcad" src="https://github.com/user-attachments/assets/ee4c29c2-1b1d-4be5-953a-98728d893503" />
