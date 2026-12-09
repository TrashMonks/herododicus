from aiohttp import ClientSession
from discord import Attachment
from config import Config
from log import log

async def create_issue(config: Config, title: str, description: str):
    async with ClientSession() as session:
        async with session.post(
            url=config.issues_url,
            json={
                'title': title,
                'description': description,
                'labels': 'source::cryptogull',
            },
            headers={'PRIVATE-TOKEN': config.tracker_token},
        ) as response:
            log.debug(response)

async def upload_attachments(
    config: Config,
    attachments: list[Attachment]
) -> list[str]:
    log.debug('TODO: upload_attachments')
    return []
