#!/usr/bin/env python3
"""
DocSeek Medical Front Desk Voice Agent

A realtime voice agent for appointment scheduling, patient intake, and medical office support.
POC add-on: mock health-report tool (Alex Demo / MOCK-HR-0001) — demo data only.

Usage:
    python src/agent.py console       # Interactive console mode (primary demo)
    python src/agent.py dev           # Development with hot reload
    python src/agent.py start         # Production mode
    python src/agent.py download-files # Download required models
"""

from __future__ import annotations

import logging

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    JobProcess,
    RunContext,
    cli,
    function_tool,
)
from livekit.plugins import deepgram, openai, silero

from docseek_voice_agent.clinic_config import get_clinic_profile
from docseek_voice_agent.clinic_logic import MedicalAgentPrompt
from docseek_voice_agent.config import settings
from docseek_voice_agent.health_report import (
    HEALTH_REPORT_TOOL_INSTRUCTIONS,
    spoken_summary,
)

load_dotenv(".env.local")

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def build_system_prompt() -> str:
    """Build front-desk instructions plus mock health-report demo rules."""
    clinic_name = settings.clinic_name
    doctor_name = None

    if settings.clinic_id:
        clinic_profile = get_clinic_profile(settings.clinic_id)
        if clinic_profile:
            clinic_name = clinic_profile.name
            logger.info("Loaded clinic profile: %s", clinic_profile.name)
            if settings.doctor_id:
                doctor = clinic_profile.get_doctor_by_id(settings.doctor_id)
                if doctor:
                    doctor_name = doctor.name
                    logger.info("Agent focused on doctor: %s", doctor_name)
                else:
                    logger.warning("Doctor ID not found in clinic: %s", settings.doctor_id)
        else:
            logger.warning("Clinic profile not found: %s", settings.clinic_id)

    system_prompt = MedicalAgentPrompt.system_prompt(clinic_name, doctor_name)
    if doctor_name:
        system_prompt += f"\n\n{MedicalAgentPrompt.doctor_info_prompt(doctor_name)}"
    system_prompt += f"\n\n{HEALTH_REPORT_TOOL_INSTRUCTIONS}"
    return system_prompt


class MedicalFrontDeskAgent(Agent):
    """Front-desk voice agent with a mock health-report tool for the POC walk."""

    def __init__(self, instructions: str) -> None:
        super().__init__(instructions=instructions)

    @function_tool
    async def get_health_report(self, context: RunContext) -> str:
        """Pull the demo mock health report (Alex Demo / MOCK-HR-0001).

        Call this when the guest asks for their health report, labs, vitals, or visit summary.
        Never invent labs — always use this tool. Returns demo data only.
        """
        logger.info("get_health_report tool called (mock fixture MOCK-HR-0001)")
        return spoken_summary()

    async def on_enter(self) -> None:
        await self.session.generate_reply(
            instructions=(
                f"Greet the caller warmly for {settings.clinic_name}. "
                "Offer to help with appointments or questions."
            )
        )


def prewarm(proc: JobProcess) -> None:
    """Load Silero VAD once per process."""
    logger.info("Prewarming speech models...")
    proc.userdata["vad"] = silero.VAD.load()


server = AgentServer()
server.setup_fnc = prewarm


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    """Main entrypoint for the voice agent session."""
    logger.info("Starting medical front desk agent in room: %s", ctx.room.name)
    ctx.log_context_fields = {"room": ctx.room.name}

    instructions = build_system_prompt()
    logger.info(
        "Using STT deepgram, LLM %s, TTS openai/%s",
        settings.llm_model,
        settings.tts_voice,
    )

    session = AgentSession(
        vad=ctx.proc.userdata["vad"],
        stt=deepgram.STT(model="nova-3"),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=openai.TTS(voice=settings.tts_voice),
    )

    await session.start(
        agent=MedicalFrontDeskAgent(instructions=instructions),
        room=ctx.room,
    )
    await ctx.connect()
    logger.info("Agent started and ready for interactions")


def main() -> None:
    """CLI entry point."""
    cli.run_app(server)


if __name__ == "__main__":
    main()
