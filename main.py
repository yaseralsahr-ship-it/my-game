
import pygame, sys, random, math
from save_system import SaveSystem
from store import SKINS, UPGRADES
pygame.init()
W,H=900,600
screen=pygame.display.set_mode((W,H)); pygame.display.set_caption("My Game")
clock=pygame.time.Clock(); font=pygame.font.SysFont(None,34); big=pygame.font.SysFont(None,54)
save=SaveSystem(); data=save.load()
def text(t,x,y,f=font,c=(255,255,255)): screen.blit(f.render(str(t),True,c),(x,y))
def button(r,t):
    pygame.draw.rect(screen,(50,120,220),r,border_radius=10); text(t,r.x+15,r.y+12); return r

state="menu"
player=pygame.Rect(430,280,40,40)
coins=[pygame.Rect(random.randint(30,840),random.randint(80,520),18,18) for _ in range(8)]
bullets=[]; facing=(1,0); dash_timer=0

while True:
    clicked=False
    for e in pygame.event.get():
        if e.type==pygame.QUIT: save.save(data); pygame.quit(); sys.exit()
        if e.type==pygame.MOUSEBUTTONDOWN: clicked=True
        if e.type==pygame.KEYDOWN and state=="game" and e.key==pygame.K_SPACE:
            # مسافة = إطلاق / ضربة باتجاه الحركة
            bullets.append([player.centerx,player.centery,facing[0]*10,facing[1]*10])
    mouse=pygame.mouse.get_pos()
    skin=next(s for s in SKINS if s["id"]==data["selected_skin"])
    screen.fill(skin["bg"])
    text(f"Coins: {data['coins']}  Gems: {data['gems']}  Level: {data['level']}",20,15)

    if state=="menu":
        text("MY GAME",350,110,big)
        pygame.draw.rect(screen,skin["color"],(430,210,40,40),border_radius=8)
        text(skin["name"],405,265)
        text("W A S D : Move     SPACE : Shoot",270,320)
        b1=button(pygame.Rect(350,380,200,55),"PLAY")
        b2=button(pygame.Rect(350,450,200,55),"STORE")
        if clicked and b1.collidepoint(mouse): state="game"
        if clicked and b2.collidepoint(mouse): state="store"

    elif state=="game":
        speed=4+data["upgrades"].get("speed",0)
        keys=pygame.key.get_pressed()
        if keys[pygame.K_w]: player.y-=speed; facing=(0,-1)
        if keys[pygame.K_s]: player.y+=speed; facing=(0,1)
        if keys[pygame.K_a]: player.x-=speed; facing=(-1,0)
        if keys[pygame.K_d]: player.x+=speed; facing=(1,0)
        player.clamp_ip(screen.get_rect())

        for c in coins[:]:
            pygame.draw.circle(screen,(255,210,0),c.center,9)
            if player.colliderect(c):
                coins.remove(c); data["coins"]+=10
                coins.append(pygame.Rect(random.randint(30,840),random.randint(80,520),18,18))
                if data["coins"]%200==0: data["level"]+=1
                save.save(data)
        for b in bullets[:]:
            b[0]+=b[2]; b[1]+=b[3]
            pygame.draw.circle(screen,(255,255,255),(int(b[0]),int(b[1])),5)
            if not (0<b[0]<W and 0<b[1]<H): bullets.remove(b)

        size=40+data["upgrades"].get("size",0)*4
        pygame.draw.rect(screen,skin["color"],(player.x,player.y,size,size),border_radius=8)
        # دليل التحكم مثل صورتك
        text("W",player.x+12,player.y-35); text("A",player.x-28,player.y+8)
        text("D",player.x+size+10,player.y+8); text("S",player.x+12,player.y+size+8)
        text("SPACE",780,550)
        b=button(pygame.Rect(20,530,140,50),"BACK")
        if clicked and b.collidepoint(mouse): state="menu"
        if keys[pygame.K_ESCAPE]: state="menu"

    elif state=="store":
        text("STORE",380,55,big); y=130
        for s in SKINS:
            pygame.draw.rect(screen,s["color"],(140,y,36,36),border_radius=7)
            owned=s["id"] in data["owned_skins"]
            text(f"{s['name']} - {'OWNED' if owned else str(s['price'])+' coins'}",200,y+5)
            b=button(pygame.Rect(650,y,170,45),"SELECT" if owned else "BUY")
            if clicked and b.collidepoint(mouse):
                if owned: data["selected_skin"]=s["id"]
                elif data["coins"]>=s["price"]:
                    data["coins"]-=s["price"]; data["owned_skins"].append(s["id"]); data["selected_skin"]=s["id"]
                save.save(data)
            y+=65
        y+=15; text("UPGRADES",370,y); y+=50
        for u in UPGRADES:
            lvl=data["upgrades"].get(u["id"],0); price=u["base_price"]*(lvl+1)
            text(f"{u['name']} Lv.{lvl} - {price} coins",200,y)
            b=button(pygame.Rect(650,y,170,45),"UPGRADE")
            if clicked and b.collidepoint(mouse) and data["coins"]>=price:
                data["coins"]-=price; data["upgrades"][u["id"]]=lvl+1; save.save(data)
            y+=55
        b=button(pygame.Rect(20,530,140,50),"BACK")
        if clicked and b.collidepoint(mouse): state="menu"

    pygame.display.flip(); clock.tick(60)
