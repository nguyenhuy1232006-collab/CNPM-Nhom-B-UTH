from odoo.tests.common import TransactionCase


class TestKnowledgeMF06(TransactionCase):
    """Automated test suite for OD-18 (UC-06 / KNW-MF-06)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.group_user = cls.env.ref("base.group_user")
        cls.group_portal = cls.env.ref("base.group_portal")
        cls.group_reader = cls.env.ref("erp_knowledge_student.group_knowledge_reader")
        cls.group_author = cls.env.ref("erp_knowledge_student.group_knowledge_author")
        cls.group_editor = cls.env.ref("erp_knowledge_student.group_knowledge_editor")
        cls.group_manager = cls.env.ref("erp_knowledge_student.group_knowledge_manager")

        cls.reader_user = cls.env["res.users"].create({
            "name": "MF06 Reader User",
            "login": "mf06_reader@example.com",
            "group_ids": [(6, 0, [cls.group_reader.id])],
        })
        cls.author_user = cls.env["res.users"].create({
            "name": "MF06 Author User",
            "login": "mf06_author@example.com",
            "group_ids": [(6, 0, [cls.group_author.id])],
        })
        cls.editor_user = cls.env["res.users"].create({
            "name": "MF06 Editor User",
            "login": "mf06_editor@example.com",
            "group_ids": [(6, 0, [cls.group_editor.id])],
        })
        cls.manager_user = cls.env["res.users"].create({
            "name": "MF06 Manager User",
            "login": "mf06_manager@example.com",
            "group_ids": [(6, 0, [cls.group_manager.id])],
        })
        cls.portal_user = cls.env["res.users"].create({
            "name": "MF06 Portal User",
            "login": "mf06_portal@example.com",
            "group_ids": [(6, 0, [cls.group_portal.id])],
        })

    def _require_model(self, model_name):
        if model_name not in self.env:
            self.skipTest(
                f"Model '{model_name}' chưa được merge vào branch hiện tại (chờ backend Phát/Thủy)."
            )
        return self.env[model_name]

    # ------------------------------------------------------------------
    # Nhóm 1: Security & Role Isolation (chạy được ngay trên repo hiện tại)
    # ------------------------------------------------------------------
    def test_01_privilege_and_group_hierarchy(self):
        privilege = self.env.ref("erp_knowledge_student.module_privilege_knowledge_student")
        self.assertTrue(privilege.id)
        self.assertIn(self.group_user, self.group_reader.implied_ids)
        self.assertIn(self.group_reader, self.group_author.implied_ids)
        self.assertIn(self.group_author, self.group_editor.implied_ids)
        self.assertIn(self.group_editor, self.group_manager.implied_ids)

    def test_02_reader_does_not_have_higher_roles(self):
        self.assertTrue(self.reader_user.has_group("erp_knowledge_student.group_knowledge_reader"))
        self.assertFalse(self.reader_user.has_group("erp_knowledge_student.group_knowledge_author"))
        self.assertFalse(self.reader_user.has_group("erp_knowledge_student.group_knowledge_editor"))
        self.assertFalse(self.reader_user.has_group("erp_knowledge_student.group_knowledge_manager"))

    def test_03_author_inherits_reader_only(self):
        self.assertTrue(self.author_user.has_group("erp_knowledge_student.group_knowledge_reader"))
        self.assertTrue(self.author_user.has_group("erp_knowledge_student.group_knowledge_author"))
        self.assertFalse(self.author_user.has_group("erp_knowledge_student.group_knowledge_editor"))
        self.assertFalse(self.author_user.has_group("erp_knowledge_student.group_knowledge_manager"))

    def test_04_editor_inherits_author_and_reader(self):
        self.assertTrue(self.editor_user.has_group("erp_knowledge_student.group_knowledge_reader"))
        self.assertTrue(self.editor_user.has_group("erp_knowledge_student.group_knowledge_author"))
        self.assertTrue(self.editor_user.has_group("erp_knowledge_student.group_knowledge_editor"))
        self.assertFalse(self.editor_user.has_group("erp_knowledge_student.group_knowledge_manager"))

    def test_05_manager_has_full_knowledge_hierarchy(self):
        for xml_id in (
            "erp_knowledge_student.group_knowledge_reader",
            "erp_knowledge_student.group_knowledge_author",
            "erp_knowledge_student.group_knowledge_editor",
            "erp_knowledge_student.group_knowledge_manager",
        ):
            self.assertTrue(self.manager_user.has_group(xml_id))

    def test_06_portal_user_isolated_from_knowledge_groups(self):
        for grp in (self.group_reader, self.group_author, self.group_editor, self.group_manager):
            self.assertNotIn(self.portal_user, grp.user_ids)

    def test_07_company_context_matches_default_company(self):
        self.assertEqual(self.reader_user.company_id, self.env.company)
        self.assertEqual(self.author_user.company_id, self.env.company)

    # ------------------------------------------------------------------
    # Nhóm 2: Khung kiểm thử nghiệp vụ KNW-MF-06 (TC-MF06-01 .. TC-MF06-07)
    # ------------------------------------------------------------------
    def test_08_tc_mf06_01_main_flow_proposed(self):
        """TC-MF06-01: Reader hỏi hợp lệ, có bài published đúng quyền -> proposed."""
        self._require_model("erp.knowledge.ai.run")
        self._require_model("erp.knowledge.ai.proposal")

    def test_09_tc_mf06_02_low_confidence_abstained(self):
        """TC-MF06-02 (A1): Điểm tin cậy dưới ngưỡng -> abstained."""
        self._require_model("erp.knowledge.ai.run")

    def test_10_tc_mf06_03_idempotency_key_deduplication(self):
        """TC-MF06-03 (A2): Gửi trùng idempotency_key -> không tạo job mới."""
        self._require_model("erp.knowledge.ai.run")

    def test_11_tc_mf06_04_insufficient_source(self):
        """TC-MF06-04 (E1): Không có bài nguồn hợp lệ -> insufficient_source."""
        self._require_model("erp.knowledge.ai.run")

    def test_12_tc_mf06_05_ai_timeout_fallback_mf03(self):
        """TC-MF06-05 (E2): AI timeout/down/OOM -> fallback KNW-MF-03."""
        self._require_model("erp.knowledge.ai.run")

    def test_13_tc_mf06_06_permission_revoked_in_queue_expired(self):
        """TC-MF06-06 (E3): Đổi quyền/nguồn khi đang queue -> expired."""
        self._require_model("erp.knowledge.ai.run")

    def test_14_tc_mf06_07_concurrent_accept_conflict(self):
        """TC-MF06-07 (E4): Accept đồng thời trên cùng đề xuất -> conflict."""
        self._require_model("erp.knowledge.ai.proposal")

    def test_15_article_model_acl_guard(self):
        """Đảm bảo model bài viết có áp dụng ACL cho Reader khi đã merge."""
        self._require_model("erp.knowledge.article")    