# =====================================================================
# ROCKY'S MILITARY — OFFICIAL 15 RULES BOT (WITH GOOGLE DOC BUTTON)
# Posts all 15 Military Rules + Punishments with your Google Doc link
# attached directly as a clickable button on the message!
# Commands: /rules_setup, /rules_panel, /rule
# Requirements: discord.py, aiohttp | Env Var: BOT_TOKEN
# =====================================================================
import asyncio
import json
import os
import time
import aiohttp
from aiohttp import web
import discord
from discord.ext import commands

TOKEN = os.getenv("BOT_TOKEN", "").strip().strip('"').strip("'")
CFG_FILE = "rockys_military_rules_cfg.json"
START_TIME, BOT_STATUS = time.time(), "Starting..."

# Official Rocky's Military Google Doc URL attached as a clickable button
RULES_DOC_URL = "https://docs.google.com/document/d/1sTDvPqqeCstEpvgmZSMyPXXUrkf6YVWcFl5asvIpa5k/edit?usp=sharing"

# All 15 Official Rules: (NumberTitle, RuleDescription, Punishment)
RULES_15 = [
    ("1. Respect All Personnel", "Treat all members and staff respectfully. Harassment, slurs, and bullying are forbidden.", "Warning ➔ Timeout ➔ Ban"),
    ("2. Follow the Chain of Command", "Obey lawful orders from NCOs, Officers, Military Command & Congress; escalate properly.", "Warning ➔ Strike ➔ Demotion"),
    ("3. Zero Toxicity, Drama & Mutiny", "No public arguments, provoking others, undermining leadership, or inciting mutiny.", "Timeout ➔ Demotion ➔ Ban"),
    ("4. Discord & Roblox TOS", "Strictly obey Discord TOS, Community Guidelines, and Roblox Community Standards.", "Immediate Ban & Report"),
    ("5. No Spamming or Mass Pinging", "No chat/emoji flooding, voice mic-spam, or unnecessary High Command/Dev pings.", "Delete + Warning ➔ Timeout"),
    ("6. No Advertising or Recruiting", "No promoting outside servers/groups or DM-recruiting Rocky's Military soldiers.", "Timeout 24h ➔ Permanent Ban"),
    ("7. No NSFW or Gore Content", "Explicit, suggestive, or graphic content is strictly banned across chats & profiles.", "Instant Permanent Ban"),
    ("8. No Impersonation / Stolen Valor", "Never impersonate Founder, Congress, Officers, or fake unearned rank tags.", "Warn ➔ Demotion ➔ Ban"),
    ("9. No Scams, Malicious Links or Doxxing", "Phishing, IP/token grabbers, fake Robux scams, or leaking personal info.", "Instant Permanent Blacklist"),
    ("10. Zero Exploiting or Glitching", "No scripts, cheats, hitbox abuse, or map glitching in Rocky's Military games.", "Instant Permanent Blacklist"),
    ("11. Uniform, Tag & Duty Discipline", "Wear authorized uniforms, keep RoWifi tags, and stay disciplined during SSUs/events.", "Event Kick ➔ Strike ➔ Demotion"),
    ("12. No TK, RDM or Disrupting Trainings", "No team-killing, RDM, trolling, or interrupting BMT, tryouts, or inspections.", "Server Kick ➔ Demotion ➔ Ban"),
    ("13. Zero Corruption or Power Abuse", "No command abuse, unlogged punishments, bribes, or bias toward friends/divisions.", "Rank Strip ➔ Discharge ➔ Ban"),
    ("14. Confidentiality & Anti-Leak", "Never leak High Command chats, IA cases, briefings, or unreleased dev assets.", "Dishonorable Discharge & Ban"),
    ("15. Proper Channels & Final Decisions", "Stay on-topic; appeal staff decisions respectfully in a ticket—never argue publicly.", "Warning ➔ Timeout"),
]


# =====================================================================
# 1. PERSISTENT CONFIG & EMBED BUILDER
# =====================================================================
def load_cfg() -> dict:
    try:
        return json.load(open(CFG_FILE, encoding="utf-8")) if os.path.exists(CFG_FILE) else {}
    except Exception:
        return {}


def save_cfg() -> None:
    try:
        json.dump(CFG, open(CFG_FILE, "w", encoding="utf-8"), indent=2)
    except Exception:
        pass


CFG = load_cfg()


def gcfg(gid: int) -> dict:
    return CFG.setdefault(str(gid), {"staff_role": 0, "agree_role": 0})


def is_staff(m: discord.Member) -> bool:
    if not isinstance(m, discord.Member):
        return False
    if m.guild_permissions.administrator or m.guild_permissions.manage_guild:
        return True
    srid = gcfg(m.guild.id)["staff_role"]
    return bool(srid and any(r.id == srid for r in m.roles))


def build_military_rules_embed(guild: discord.Guild = None) -> discord.Embed:
    """Builds the clean 15-Rule Rocky's Military embed safely within Discord limits."""
    lines = [f"**{title}**\n{desc} *(⚖️ {pun})*" for title, desc, pun in RULES_15]
    emb = discord.Embed(
        title="🪖 ROCKY'S MILITARY — OFFICIAL 15 RULES & REGULATIONS",
        description=(
            "*All Enlisted, NCOs, Officers, Military Command, and Visitors must abide by these 15 regulations across Discord & In-Game:*\n\n"
            + "\n\n".join(lines)
        ),
        color=discord.Color.from_rgb(192, 57, 43),
    )
    emb.add_field(
        name="⚠️ PUNISHMENT ESCALATION SYSTEM",
        value=(
            "🟡 **Tier 1 (Minor — Rules 2, 5, 11, 15):** Verbal Warn ➔ Strike ➔ Timeout (`10m–1h`)\n"
            "🟠 **Tier 2 (Moderate — Rules 1, 3, 6, 12):** Timeout (`1h–24h`) ➔ Demotion ➔ Kick\n"
            "🔴 **Tier 3 (Severe — Rules 4, 7, 8, 13, 14):** Rank Strip ➔ Dishonorable Discharge ➔ Ban\n"
            "⛔ **Tier 4 (Zero Tolerance — Rules 9, 10):** **Instant Permanent Ban & Military Blacklist**"
        ),
        inline=False,
    )
    if guild and guild.icon:
        emb.set_thumbnail(url=guild.icon.url)
    emb.set_footer(text="Rocky's Military High Command • Tap the button below to read the full Official Document")
    return emb


# =====================================================================
# 2. 24/7 RENDER KEEP-ALIVE WEB SERVER
# =====================================================================
async def run_web():
    app = web.Application()
    fn = lambda r: web.Response(text=f"Rocky's Military Rules Bot | Up:{int((time.time()-START_TIME)//60)}m | {BOT_STATUS}")
    app.router.add_get("/", fn)
    app.router.add_get("/health", fn)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", 10000))).start()


async def self_ping():
    await asyncio.sleep(25)
    url = os.environ.get("RENDER_EXTERNAL_URL") or f"http://127.0.0.1:{os.environ.get('PORT', 10000)}/"
    async with aiohttp.ClientSession() as s:
        while True:
            try:
                async with s.get(url, timeout=10):
                    pass
            except Exception:
                pass
            await asyncio.sleep(240)


# =====================================================================
# 3. PERSISTENT VIEW (GOOGLE DOC LINK BUTTON + AGREE BUTTON)
# =====================================================================
class RockysRulesView(discord.ui.View):
    """Attaches the clickable Official Google Doc button + Agree button directly on the message."""

    def __init__(self):
        super().__init__(timeout=None)
        # Clickable URL button linking directly to your Official Google Doc
        self.add_item(
            discord.ui.Button(
                label="Official Rules Document",
                style=discord.ButtonStyle.link,
                emoji="📄",
                url=RULES_DOC_URL,
                row=0,
            )
        )

    @discord.ui.button(
        label="I Read & Abide by All 15 Rules",
        style=discord.ButtonStyle.success,
        emoji="✅",
        custom_id="rm_rules:agree",
        row=0,
    )
    async def b_agree(self, i: discord.Interaction, b: discord.ui.Button):
        rid = gcfg(i.guild.id)["agree_role"]
        note = ""
        if rid:
            role = i.guild.get_role(rid)
            if role:
                try:
                    await i.user.add_roles(role, reason="Agreed to Rocky's Military 15 Rules")
                    note = f"\n🎖️ Granted role: {role.mention}"
                except discord.Forbidden:
                    note = "\n⚠️ *(Staff: Drag my Bot Role above that role to auto-assign it.)*"
                except Exception:
                    pass
        await i.response.send_message(
            f"✅ Thank you, {i.user.mention}! You have acknowledged all **15 Rules of Rocky's Military**. Dismissed!{note}",
            ephemeral=True,
        )


# =====================================================================
# 4. BOT CORE & SLASH COMMANDS
# =====================================================================
class RockysRulesBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents, help_command=None)
        self._synced = False

    async def setup_hook(self):
        self.add_view(RockysRulesView())
        if not self._synced:
            try:
                await self.tree.sync()
                self._synced = True
            except Exception as e:
                print(f"Sync notice: {e}")

    async def on_ready(self):
        global BOT_STATUS
        BOT_STATUS = f"ONLINE as {self.user}"
        print(f"✅ Rocky's Military Rules Bot ONLINE as {self.user}")
        try:
            await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="Rocky's Military Rules 🪖"))
        except Exception:
            pass


def reg_cmds(bot: RockysRulesBot):
    @bot.tree.command(name="rules_setup", description="Configure optional Staff Role & Auto-Role when members click Agree")
    async def s_setup(i: discord.Interaction, staff_role: discord.Role = None, agree_role: discord.Role = None):
        if not i.user.guild_permissions.administrator:
            return await i.response.send_message("❌ Administrators only.", ephemeral=True)
        c = gcfg(i.guild.id)
        if staff_role:
            c["staff_role"] = staff_role.id
        if agree_role:
            c["agree_role"] = agree_role.id
        save_cfg()
        await i.response.send_message(
            f"✅ **Rocky's Military Rules Bot Configured!**\n"
            f"🛡️ **Staff Role:** {staff_role.mention if staff_role else '*Admins Only*'}\n"
            f"🎖️ **Agree Auto-Role:** {agree_role.mention if agree_role else '*None (Optional)*'}\n"
            f"👉 Next: Go to `#📜・rules-and-handbook` and run **`/rules_panel`**!",
            ephemeral=True,
        )

    @bot.tree.command(name="rules_panel", description="Post Rocky's Military 15 Rules & Punishments with the Google Doc button!")
    async def s_panel(i: discord.Interaction):
        if not is_staff(i.user):
            return await i.response.send_message("❌ Staff / Administrators only.", ephemeral=True)
        await i.response.send_message(embed=build_military_rules_embed(i.guild), view=RockysRulesView())

    @bot.tree.command(name="rule", description="Quickly cite any of Rocky's Military 15 Rules (1-15) in chat")
    async def s_rule(i: discord.Interaction, number: int):
        if number < 1 or number > len(RULES_15):
            return await i.response.send_message("❌ Choose a rule number between **1** and **15**.", ephemeral=True)
        title, desc, pun = RULES_15[number - 1]
        emb = discord.Embed(
            title=f"🪖 Rocky's Military — Rule #{title}",
            description=f"{desc}\n\n⚖️ **Punishment:** `{pun}`",
            color=discord.Color.from_rgb(192, 57, 43),
        )
        emb.set_footer(text="Rocky's Military Code of Conduct")
        view = discord.ui.View()
        view.add_item(discord.ui.Button(label="Full Rules Document", style=discord.ButtonStyle.link, emoji="📄", url=RULES_DOC_URL))
        await i.response.send_message(embed=emb, view=view)


# =====================================================================
# 5. MAIN ENTRYPOINT (24/7 + 429 AUTO-RETRY)
# =====================================================================
async def main():
    global BOT_STATUS
    await run_web()
    asyncio.create_task(self_ping())
    if not TOKEN:
        BOT_STATUS = "MISSING BOT_TOKEN"
        print("❌ ERROR: Add BOT_TOKEN in Environment Variables!")
        while True:
            await asyncio.sleep(3600)
    w = 90
    while True:
        bot = RockysRulesBot()
        reg_cmds(bot)
        try:
            await bot.start(TOKEN)
            break
        except discord.HTTPException as e:
            await bot.close()
            if e.status == 429:
                BOT_STATUS = f"429 wait {w}s"
                await asyncio.sleep(w)
                w = min(w + 60, 300)
            else:
                await asyncio.sleep(60)
        except Exception as e:
            await bot.close()
            BOT_STATUS = f"Retry ({type(e).__name__})"
            await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())
  
