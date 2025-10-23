"""
Enterprise Forensic System - Blockchain Analysis Client
Multi-chain blockchain forensics and transaction analysis
"""

from typing import Dict, List, Any, Optional
from decimal import Decimal

from .base_client import BaseAPIClient, APIResponse
from ..config import APIConfig
from ..utils.logging_config import get_logger


logger = get_logger(__name__)


class ChainalysisClient(BaseAPIClient):
    """Chainalysis API Client for blockchain forensics"""

    def __init__(self, config: APIConfig):
        super().__init__(config, "chainalysis")

    async def validate_credentials(self) -> bool:
        """Validate Chainalysis API credentials"""
        try:
            response = await self.get("/v1/status")
            return response.is_success
        except Exception as e:
            logger.error("Chainalysis credential validation failed", error=str(e))
            return False

    async def analyze_address(
        self,
        address: str,
        blockchain: str = "bitcoin"
    ) -> Dict[str, Any]:
        """
        Analyze a blockchain address for risk factors

        Args:
            address: Blockchain address
            blockchain: Blockchain type (bitcoin, ethereum, etc.)

        Returns:
            Address analysis including risk score and entity information
        """
        logger.info("Analyzing blockchain address", address=address, blockchain=blockchain)

        response = await self.get(
            f"/v1/addresses/{blockchain}/{address}/risk"
        )

        if response.is_success:
            return response.data

        return {}

    async def get_transaction_details(
        self,
        tx_hash: str,
        blockchain: str = "bitcoin"
    ) -> Dict[str, Any]:
        """
        Get detailed transaction information

        Args:
            tx_hash: Transaction hash
            blockchain: Blockchain type

        Returns:
            Transaction details
        """
        logger.info("Fetching transaction details", tx_hash=tx_hash, blockchain=blockchain)

        response = await self.get(
            f"/v1/transactions/{blockchain}/{tx_hash}"
        )

        if response.is_success:
            return response.data

        return {}

    async def trace_funds(
        self,
        source_address: str,
        blockchain: str = "bitcoin",
        max_depth: int = 5
    ) -> Dict[str, Any]:
        """
        Trace funds from a source address

        Args:
            source_address: Source blockchain address
            blockchain: Blockchain type
            max_depth: Maximum trace depth

        Returns:
            Fund flow analysis
        """
        logger.info(
            "Tracing funds",
            source=source_address,
            blockchain=blockchain,
            max_depth=max_depth
        )

        response = await self.post(
            f"/v1/trace/{blockchain}",
            data={
                "source_address": source_address,
                "max_depth": max_depth
            }
        )

        if response.is_success:
            return response.data

        return {}

    async def identify_entity(
        self,
        address: str,
        blockchain: str = "bitcoin"
    ) -> Optional[Dict[str, Any]]:
        """
        Identify entity associated with address

        Args:
            address: Blockchain address
            blockchain: Blockchain type

        Returns:
            Entity information if available
        """
        logger.info("Identifying entity", address=address, blockchain=blockchain)

        response = await self.get(
            f"/v1/entities/{blockchain}/{address}"
        )

        if response.is_success:
            return response.data.get("entity")

        return None

    async def get_cluster_addresses(
        self,
        address: str,
        blockchain: str = "bitcoin"
    ) -> List[str]:
        """
        Get all addresses in the same cluster (controlled by same entity)

        Args:
            address: Blockchain address
            blockchain: Blockchain type

        Returns:
            List of addresses in cluster
        """
        logger.info("Fetching cluster addresses", address=address, blockchain=blockchain)

        response = await self.get(
            f"/v1/clusters/{blockchain}/{address}"
        )

        if response.is_success:
            return response.data.get("addresses", [])

        return []

    async def check_sanctions(
        self,
        address: str,
        blockchain: str = "bitcoin"
    ) -> Dict[str, Any]:
        """
        Check if address is associated with sanctioned entities

        Args:
            address: Blockchain address
            blockchain: Blockchain type

        Returns:
            Sanctions screening results
        """
        logger.info("Checking sanctions", address=address, blockchain=blockchain)

        response = await self.get(
            f"/v1/sanctions/{blockchain}/{address}"
        )

        if response.is_success:
            return response.data

        return {"is_sanctioned": False, "sanctions": []}


class BlockchainExplorerClient(BaseAPIClient):
    """Generic blockchain explorer client (Bitcoin, Ethereum, etc.)"""

    def __init__(self, config: APIConfig, blockchain: str = "bitcoin"):
        super().__init__(config, f"blockchain_{blockchain}")
        self.blockchain = blockchain

    async def validate_credentials(self) -> bool:
        """Validate blockchain API credentials"""
        try:
            response = await self.get("/status")
            return response.is_success
        except Exception as e:
            logger.error(
                f"{self.blockchain} credential validation failed",
                error=str(e)
            )
            return False

    async def get_address_balance(self, address: str) -> Decimal:
        """Get current balance for address"""
        response = await self.get(f"/address/{address}/balance")

        if response.is_success:
            balance = response.data.get("balance", "0")
            return Decimal(balance)

        return Decimal("0")

    async def get_address_transactions(
        self,
        address: str,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get transactions for address"""
        params = {
            "limit": limit,
            "offset": offset
        }

        response = await self.get(f"/address/{address}/transactions", params=params)

        if response.is_success:
            return response.data.get("transactions", [])

        return []

    async def get_transaction(self, tx_hash: str) -> Optional[Dict[str, Any]]:
        """Get transaction by hash"""
        response = await self.get(f"/transaction/{tx_hash}")

        if response.is_success:
            return response.data

        return None

    async def get_block(self, block_hash: str) -> Optional[Dict[str, Any]]:
        """Get block by hash"""
        response = await self.get(f"/block/{block_hash}")

        if response.is_success:
            return response.data

        return None

    async def get_latest_block(self) -> Optional[Dict[str, Any]]:
        """Get latest block"""
        response = await self.get("/block/latest")

        if response.is_success:
            return response.data

        return None
