from odoo.tests.common import TransactionCase


class TestKnowledgeSmoke(TransactionCase):
    def test_01_security_groups_hierarchy(self):
        viewer = self.env.ref("erp_knowledge_student.group_knowledge_viewer")
        contributor = self.env.ref("erp_knowledge_student.group_knowledge_contributor")
        editor = self.env.ref("erp_knowledge_student.group_knowledge_editor")
        manager = self.env.ref("erp_knowledge_student.group_knowledge_manager")

        self.assertTrue(viewer.id)
        self.assertIn(viewer, contributor.implied_ids)
        self.assertIn(contributor, editor.implied_ids)
        self.assertIn(editor, manager.implied_ids)
