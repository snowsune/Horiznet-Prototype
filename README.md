# Horiznet

No credit from me! Not the name anyway~ I always wanted log sync but, nextcould was kinda good enough. But with the new work put into [horizon](https://horizn.moe/)
this is a lot more possible!

LOTS of discussion in the [discord thread](https://discord.com/channels/1376931400703279196/1482800878883836068)

Some things I wanted to focus on in my own prototype.. idk if i like the idea of "branding" a user-wide sync, maybe we could leave room for that! But 
specifically shooting for self-hosting *first* was just.. better in my mind! So, I primarily
focus on that, one of the big things i wanted to do was add in a way to reverse proxy the horiznet api without neccicarily making a cname, so
you could say, host it on your own website with a smaller attack surface.

## Configuration with your Reverse proxy

..caddy todo here

## Adding Users

User registration is a pre-add kind of thing, you should use the `useraddscript` in scripts. I was thinking
it would be cool to use a default user originally but.. naw..

Matrix does this thing were encrypted logs are only decryptable later with your recovery key or by a key-handshake from known client to new unknown
client. I wont pretend i know how to do the latter of those two! But.. could be a future TODO! And people are (hopefully) already familer with
a system like that!

## Docker Compose

