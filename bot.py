from discord import (
    Attachment,
    Client,
    Intents,
    Interaction,
    Message,
    Object,
    app_commands
)
from discord.abc import Snowflake
from issue import create_issue, upload_attachments
from config import Config
from log import log

class Bot(Client):
    guild: Snowflake

    def __init__(self, config: Config):
        super().__init__(intents=Intents.default())
        self.config = config
        self.tree = app_commands.CommandTree(self)

        @self.event
        async def on_ready():
            log.info(f'Logged in as {self.user}.')

        @self.tree.context_menu()
        @app_commands.guild_only
        async def bug(interaction: Interaction, message: Message) -> None:
            try:
                await self._process(interaction, message)
            except Exception as exception:
                log.exception(exception)

    async def setup_hook(self):
        self.tree.copy_global_to(guild=Object(self.config.guild))
        await self.tree.sync(guild=Object(self.config.guild))

    def run_bot(self):
        super().run(self.config.discord_token)

    async def _process(self, interaction: Interaction, message: Message):
        await interaction.response.defer(ephemeral=True)
        await message.add_reaction(self.config.begun_emoji)

        if message.message_snapshots:
            forwarded = True
            snapshot_contents: list[str] = []
            attachments: list[Attachment] = []

            for snapshot in message.message_snapshots:
                snapshot_contents.append(snapshot.content)
                attachments += snapshot.attachments

            description = '\n\n'.join(snapshot_contents)
        else:
            forwarded = False
            description = message.content
            attachments = message.attachments

        title = description

        if hasattr(message.channel, 'name') and \
        isinstance(message.channel.name, str): # type: ignore
            title = f'[#{message.channel.name}] {title}' # type: ignore

        title = title[:self.config.max_title]

        if not forwarded:
            description = f'<{message.author.display_name}> {description}'

        attachmentTexts = await upload_attachments(self.config, attachments)
        attachmentTextJoined = '\n'.join(attachmentTexts)

        description = f'''\
Cross-posted by {interaction.user.display_name}

Message ([jump]({message.jump_url})):

> {description}

{attachmentTextJoined}'''

        issue_url = await create_issue(
            self.config,
            title=title,
            description=description
        )
        await message.add_reaction(self.config.success_emoji)
        await interaction.followup.send(
            self.config.success_text.format(
                issue_url=issue_url,
                jump_url=message.jump_url,
            ),
            ephemeral=True,
        )
