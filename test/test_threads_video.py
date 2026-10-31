import unittest
from unittest.mock import AsyncMock, patch

from parsehub import ParseHub
from parsehub.provider_api.threads import ThreadsAPI
from parsehub.types import VideoRef


class TestThreadsVideoUrl(unittest.IsolatedAsyncioTestCase):
    async def test_video_url_extracts_video_through_provider(self):
        url = "https://www.threads.com/@onyourch__loe/video/DdDmhIokdZC/video-%E8%B7%9F/"
        post = {
            "code": "DdDmhIokdZC",
            "caption": {"text": "影片貼文"},
            "media_type": 2,
            "original_width": 720,
            "original_height": 1280,
            "image_versions2": {"candidates": [{"url": "https://cdn.example/thumb.jpg"}]},
            "video_versions": [{"url": "https://cdn.example/video.mp4"}],
        }
        payload = {"data": {"data": {"edges": [{"node": {"thread_items": [{"post": post}]}}]}}}
        post_graphql = AsyncMock(return_value=payload)

        with patch("parsehub.provider_api.threads.ThreadsAPI._post_graphql", new=post_graphql):
            result = await ParseHub().parse(url)

        self.assertEqual(result.content, "影片貼文")
        self.assertEqual(len(result.media), 1)
        self.assertIsInstance(result.media[0], VideoRef)
        self.assertEqual(result.media[0].url, "https://cdn.example/video.mp4")
        self.assertEqual(
            post_graphql.await_args.kwargs["variables"]["postID"],
            str(ThreadsAPI.shortcode_to_pk("DdDmhIokdZC")),
        )
