"""LangGraph multi-agent workflow definition for Freshline.

Wires the ten agents into a StateGraph as described in the technical
architecture document.
"""

from langgraph.graph import StateGraph

from src.workflows.state import FreshlineState
from src.agents.transcription_agent import TranscriptionAgent
from src.agents.intent_agent import IntentAgent
from src.agents.catalog_agent import CatalogAgent
from src.agents.quantity_agent import QuantityAgent
from src.agents.order_agent import OrderAgent
from src.agents.address_agent import AddressAgent
from src.agents.delivery_agent import DeliveryAgent
from src.agents.invoice_agent import InvoiceAgent
from src.agents.dashboard_agent import DashboardAgent


def build_graph() -> StateGraph:
    """Build the Freshline ordering StateGraph."""
    workflow = StateGraph(FreshlineState)

    workflow.add_node("transcription", TranscriptionAgent().transcribe)
    workflow.add_node("intent", IntentAgent().classify)
    workflow.add_node("catalog", CatalogAgent().match)
    workflow.add_node("quantity", QuantityAgent().normalize)
    workflow.add_node("order", OrderAgent().add_item)
    workflow.add_node("address", AddressAgent().resolve)
    workflow.add_node("delivery", DeliveryAgent().send_slot_picker)
    workflow.add_node("invoice", InvoiceAgent().generate)
    workflow.add_node("dashboard", DashboardAgent().push_order)

    workflow.set_entry_point("intent")

    return workflow
