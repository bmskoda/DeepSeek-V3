"""
Enterprise Forensic System - USPTO API Client
Patent search and analysis through USPTO API
"""

from typing import Dict, List, Any, Optional
from datetime import datetime

from .base_client import BaseAPIClient, APIResponse
from ..config import APIConfig
from ..utils.logging_config import get_logger


logger = get_logger(__name__)


class USPTOClient(BaseAPIClient):
    """USPTO (United States Patent and Trademark Office) API Client"""

    def __init__(self, config: APIConfig):
        super().__init__(config, "uspto")

    async def validate_credentials(self) -> bool:
        """Validate USPTO API credentials"""
        try:
            # USPTO doesn't have a dedicated auth endpoint, so we test with a simple query
            response = await self.search_patents(
                query="test",
                start=0,
                rows=1
            )
            return response.is_success
        except Exception as e:
            logger.error("USPTO credential validation failed", error=str(e))
            return False

    async def search_patents(
        self,
        query: str,
        start: int = 0,
        rows: int = 10,
        sort: str = "date_produced desc"
    ) -> APIResponse:
        """
        Search patents using USPTO API

        Args:
            query: Search query (can use Lucene syntax)
            start: Starting row for pagination
            rows: Number of results to return
            sort: Sort order

        Returns:
            APIResponse with patent search results

        Example query formats:
            - Inventor name: 'inventor_name:"John Smith"'
            - Date range: 'patent_date:[1985-08-20 TO 2025-12-31]'
            - Technology: 'patent_title:battery OR patent_abstract:battery'
        """
        params = {
            "q": query,
            "start": start,
            "rows": rows,
            "sort": sort
        }

        logger.info(
            "Searching USPTO patents",
            query=query,
            start=start,
            rows=rows
        )

        return await self.get("/patents/search", params=params)

    async def search_patents_by_inventor(
        self,
        inventor_name: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        technology_keywords: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search patents by inventor name with optional filters

        Args:
            inventor_name: Name of inventor
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            technology_keywords: List of technology keywords

        Returns:
            List of patent records
        """
        # Build query
        query_parts = [f'inventor_name:"{inventor_name}"']

        if start_date and end_date:
            query_parts.append(f'patent_date:[{start_date} TO {end_date}]')

        if technology_keywords:
            tech_query = " OR ".join(
                f'(patent_title:{kw} OR patent_abstract:{kw})'
                for kw in technology_keywords
            )
            query_parts.append(f'({tech_query})')

        query = " AND ".join(query_parts)

        # Execute search with pagination
        all_patents = []
        start = 0
        rows = 100

        while True:
            response = await self.search_patents(
                query=query,
                start=start,
                rows=rows
            )

            if not response.is_success:
                logger.error("Patent search failed", query=query)
                break

            patents = response.data.get("patents", [])
            if not patents:
                break

            all_patents.extend(patents)
            start += rows

            # Check if we've retrieved all results
            total = response.data.get("total", 0)
            if start >= total:
                break

        logger.info(
            "Completed patent search",
            inventor=inventor_name,
            total_patents=len(all_patents)
        )

        return all_patents

    async def get_patent_details(self, patent_number: str) -> APIResponse:
        """
        Get detailed information for a specific patent

        Args:
            patent_number: Patent number

        Returns:
            APIResponse with patent details
        """
        logger.info("Fetching patent details", patent_number=patent_number)
        return await self.get(f"/patents/{patent_number}")

    async def search_trademarks(
        self,
        query: str,
        start: int = 0,
        rows: int = 10
    ) -> APIResponse:
        """
        Search trademarks using USPTO API

        Args:
            query: Search query
            start: Starting row for pagination
            rows: Number of results to return

        Returns:
            APIResponse with trademark search results
        """
        params = {
            "q": query,
            "start": start,
            "rows": rows
        }

        logger.info("Searching USPTO trademarks", query=query)
        return await self.get("/trademarks/search", params=params)

    async def search_trademarks_by_owner(
        self,
        owner_name: str
    ) -> List[Dict[str, Any]]:
        """
        Search trademarks by owner name

        Args:
            owner_name: Name of trademark owner

        Returns:
            List of trademark records
        """
        query = f'owner_name:"{owner_name}"'

        all_trademarks = []
        start = 0
        rows = 100

        while True:
            response = await self.search_trademarks(
                query=query,
                start=start,
                rows=rows
            )

            if not response.is_success:
                break

            trademarks = response.data.get("trademarks", [])
            if not trademarks:
                break

            all_trademarks.extend(trademarks)
            start += rows

            total = response.data.get("total", 0)
            if start >= total:
                break

        logger.info(
            "Completed trademark search",
            owner=owner_name,
            total_trademarks=len(all_trademarks)
        )

        return all_trademarks

    async def get_assignment_records(
        self,
        patent_number: Optional[str] = None,
        assignor: Optional[str] = None,
        assignee: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get patent assignment records (ownership transfers)

        Args:
            patent_number: Patent number
            assignor: Name of party assigning rights
            assignee: Name of party receiving rights

        Returns:
            List of assignment records
        """
        query_parts = []

        if patent_number:
            query_parts.append(f'patent_number:{patent_number}')
        if assignor:
            query_parts.append(f'assignor_name:"{assignor}"')
        if assignee:
            query_parts.append(f'assignee_name:"{assignee}"')

        if not query_parts:
            raise ValueError("At least one search parameter must be provided")

        query = " AND ".join(query_parts)

        response = await self.get("/assignments/search", params={"q": query})

        if response.is_success:
            return response.data.get("assignments", [])

        return []
