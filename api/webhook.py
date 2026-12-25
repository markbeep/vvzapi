import httpx

from api.core.env import Settings


async def send_flagged_webhook(*, unit_id: int, reason: str = ""):
    webhook_url = Settings().flag_webhook
    if not webhook_url:
        return

    content = f"Unit {unit_id} has been flagged. [VISIT HERE](<https://vvzapi.ch/unit/{unit_id}>)"
    # one line, and short enough to stay under Discord's 2000 character limit
    reason = " ".join(reason.split())[:500].replace("`", "'")
    if reason:
        # inline code so visitor text can't render as links, embeds or other markdown
        content += f"\n> `{reason}`"

    async with httpx.AsyncClient() as client:
        # visitor text must never ping anyone
        await client.post(
            webhook_url,
            json={"content": content, "allowed_mentions": {"parse": []}},
        )
