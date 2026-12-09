from io import BytesIO
from aiohttp import ClientSession, FormData
from discord import Attachment
from config import Config
from log import log

async def create_issue(config: Config, title: str, description: str) -> str:
    async with ClientSession() as session:
        async with session.post(
            url=config.issues_url,
            json={
                'title': title,
                'description': description,
                'labels': config.issue_label,
            },
            headers={'PRIVATE-TOKEN': config.tracker_token},
        ) as response:
            log.debug(response)
            responseDict = await response.json()
            log.debug(responseDict)
            return responseDict.get('web_url')

async def upload_attachments(
    config: Config,
    attachments: list[Attachment]
) -> list[str]:
    results: list[str] = []

    async with ClientSession() as session:
        for count, attachment in enumerate(attachments):
            log.info(f'Uploading attachment {count}: {attachment.filename} ({attachment.size} bytes)')
            stream = BytesIO()
            await attachment.save(stream, seek_begin=True)
            data = FormData()
            data.add_field('file', stream, filename=attachment.filename)

            async with session.post(
                config.attach_url,
                data=data,
                headers={'PRIVATE-TOKEN': config.tracker_token}
            ) as response:
                log.debug(response)
                responseDict = await response.json()
                log.debug(responseDict)
                results.append(responseDict.get('markdown'))

    return results
