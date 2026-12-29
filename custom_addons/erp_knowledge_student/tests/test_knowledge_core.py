import hashlib

from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install", "knowledge_core")
class TestKnowledgeCore(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company_a = cls.env.company
        cls.company_b = cls.env["res.company"].create({"name": "Company B Test"})

        cls.group_author = cls.env.ref(
            "erp_knowledge_student.group_knowledge_author"
        )
        cls.group_reader = cls.env.ref(
            "erp_knowledge_student.group_knowledge_reader"
        )
        cls.group_user = cls.env.ref("base.group_user")

        cls.author_a = cls.env["res.users"].create({
            "name": "Knowledge Author A",
            "login": "knw_author_a_test",
            "company_id": cls.company_a.id,
            "company_ids": [(6, 0, [cls.company_a.id])],
            "group_ids": [(6, 0, [cls.group_user.id, cls.group_author.id])],
        })
        cls.author_a2 = cls.env["res.users"].create({
            "name": "Knowledge Author A2",
            "login": "knw_author_a2_test",
            "company_id": cls.company_a.id,
            "company_ids": [(6, 0, [cls.company_a.id])],
            "group_ids": [(6, 0, [cls.group_user.id, cls.group_author.id])],
        })
        cls.reader_a = cls.env["res.users"].create({
            "name": "Knowledge Reader A",
            "login": "knw_reader_a_test",
            "company_id": cls.company_a.id,
            "company_ids": [(6, 0, [cls.company_a.id])],
            "group_ids": [(6, 0, [cls.group_user.id, cls.group_reader.id])],
        })
        cls.author_b = cls.env["res.users"].create({
            "name": "Knowledge Author B",
            "login": "knw_author_b_test",
            "company_id": cls.company_b.id,
            "company_ids": [(6, 0, [cls.company_b.id])],
            "group_ids": [(6, 0, [cls.group_user.id, cls.group_author.id])],
        })

        cls.topic_a = cls.env["erp.knowledge.topic"].sudo().create({
            "name": "Topic A Test",
            "code": "TOPIC-A-TEST",
            "company_id": cls.company_a.id,
        })
        cls.topic_b = cls.env["erp.knowledge.topic"].sudo().create({
            "name": "Topic B Test",
            "code": "TOPIC-B-TEST",
            "company_id": cls.company_b.id,
        })

        cls.Article = cls.env["erp.knowledge.article"]
        cls.Version = cls.env["erp.knowledge.article.version"]

    def _create_article_as(self, user, **kwargs):
        vals = {
            "name": "Test Knowledge Article",
            "topic_id": (
                self.topic_a.id
                if user.company_id == self.company_a
                else self.topic_b.id
            ),
            "scope": "private",
        }
        vals.update(kwargs)
        return self.Article.with_user(user).create(vals)

    def _create_version_as(self, user, article, version_no=1, **kwargs):
        vals = {
            "article_id": article.id,
            "version_no": version_no,
            "title_snapshot": f"Title v{version_no}",
            "content_markdown": f"## Heading v{version_no}\nSample content.",
        }
        vals.update(kwargs)
        return self.Version.with_user(user).create(vals)

    def test_01_author_can_create_draft_article(self):
        article = self._create_article_as(self.author_a, name="Draft Article 01")
        self.assertEqual(article.state, "draft")
        self.assertEqual(article.owner_id, self.author_a)
        self.assertEqual(article.author_id, self.author_a)
        self.assertEqual(article.company_id, self.company_a)

    def test_02_reader_cannot_create_article(self):
        with self.assertRaises(AccessError):
            self._create_article_as(self.reader_a, name="Unauthorized Article")

    def test_03_create_other_owner_raises_access_error(self):
        with self.assertRaises(AccessError):
            self._create_article_as(
                self.author_a,
                name="Spoofed Owner",
                owner_id=self.author_a2.id,
            )

    def test_04_create_other_author_raises_access_error(self):
        with self.assertRaises(AccessError):
            self._create_article_as(
                self.author_a,
                name="Spoofed Author",
                author_id=self.author_a2.id,
            )

    def test_05_create_other_company_raises_access_error(self):
        with self.assertRaises(AccessError):
            self._create_article_as(
                self.author_a,
                name="Cross Company Create",
                company_id=self.company_b.id,
            )

    def test_06_create_non_draft_state_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            self._create_article_as(
                self.author_a,
                name="Direct Publish Attempt",
                state="published",
            )

    def test_07_owner_can_edit_draft_article_name(self):
        article = self._create_article_as(self.author_a, name="Original Name")
        article.with_user(self.author_a).write({"name": "Updated Name"})
        self.assertEqual(article.name, "Updated Name")

    def test_08_write_protected_fields_raises_access_error(self):
        article = self._create_article_as(self.author_a, name="Protected Test")
        for vals in [
            {"state": "published"},
            {"scope": "company"},
            {"owner_id": self.author_a2.id},
            {"lock_version": 99},
        ]:
            with self.assertRaises(AccessError):
                article.with_user(self.author_a).write(vals)

    def test_09_non_owner_cannot_edit_article(self):
        article = self._create_article_as(self.author_a, name="Owner Only Edit")
        with self.assertRaises(AccessError):
            article.with_user(self.author_a2).write({"name": "Hijacked Name"})

    def test_10_cannot_edit_published_article_directly(self):
        article = self._create_article_as(self.author_a, name="Published Article")
        article._set_workflow_values({
            "state": "published",
            "published_at": fields.Datetime.now(),
        })
        with self.assertRaises(AccessError):
            article.with_user(self.author_a).write({"name": "Edit After Publish"})

    def test_11_cannot_edit_article_with_pending_review_version(self):
        article = self._create_article_as(self.author_a, name="Under Review")
        version = self._create_version_as(self.author_a, article, version_no=1)
        version._set_workflow_values({"state": "pending_review"})
        with self.assertRaises(UserError):
            article.with_user(self.author_a).write({"name": "Edit During Review"})

    def test_12_circular_parent_hierarchy_raises_validation_error(self):
        parent = self._create_article_as(self.author_a, name="Parent")
        child = self._create_article_as(
            self.author_a, name="Child", parent_id=parent.id
        )
        with self.assertRaises(ValidationError):
            parent.with_user(self.author_a).write({"parent_id": child.id})

    def test_13_parent_child_different_company_raises_validation_error(self):
        parent_b = self._create_article_as(self.author_b, name="Parent B")
        with self.assertRaises(ValidationError):
            self._create_article_as(
                self.author_a, name="Child A", parent_id=parent_b.id
            )

    def test_14_parent_child_different_scope_raises_validation_error(self):
        parent = self._create_article_as(
            self.author_a, name="Private Parent", scope="private"
        )
        with self.assertRaises(ValidationError):
            self._create_article_as(
                self.author_a,
                name="Company Child",
                parent_id=parent.id,
                scope="company",
            )

    def test_15_archive_without_reason_raises_validation_error(self):
        article = self._create_article_as(self.author_a, name="To Archive")
        with self.assertRaises(ValidationError):
            article._set_workflow_values({"state": "archived"})

    def test_16_cannot_delete_article_with_version_history(self):
        article = self._create_article_as(self.author_a, name="Has History")
        self._create_version_as(self.author_a, article, version_no=1)
        with self.assertRaises(ValidationError):
            article.sudo().unlink()

    def test_17_version_snapshot_hash_and_protected_write(self):
        article = self._create_article_as(self.author_a, name="Hash Test")
        title = "Version 1 Title"
        content = "Hello **Odoo**"
        version = self._create_version_as(
            self.author_a,
            article,
            version_no=1,
            title_snapshot=title,
            content_markdown=content,
        )
        expected = hashlib.sha256(
            f"{title}\n{content}".encode("utf-8")
        ).hexdigest()
        self.assertEqual(version.snapshot_hash, expected)
        self.assertEqual(version.state, "draft")
        self.assertTrue(version.content_html)
        with self.assertRaises(AccessError):
            version.with_user(self.author_a).write({"state": "approved"})

    def test_18_submitted_version_is_immutable_and_undeletable(self):
        article = self._create_article_as(self.author_a, name="Immutable Test")
        version = self._create_version_as(self.author_a, article, version_no=1)
        version._set_workflow_values({"state": "current"})
        with self.assertRaises(UserError):
            version.with_user(self.author_a).write(
                {"title_snapshot": "Tampered Title"}
            )
        with self.assertRaises(UserError):
            version.sudo().unlink()

    def test_19_reader_only_sees_published_company_articles(self):
        draft_art = self._create_article_as(
            self.author_a, name="Draft Private", scope="private"
        )
        pub_art = self._create_article_as(
            self.author_a, name="Published Company", scope="company"
        )
        ver = self._create_version_as(self.author_a, pub_art, version_no=1)
        ver._set_workflow_values({"state": "current"})
        pub_art._set_workflow_values({
            "state": "published",
            "current_version_id": ver.id,
            "published_at": fields.Datetime.now(),
        })

        visible = self.Article.with_user(self.reader_a).search([
            ("id", "in", [draft_art.id, pub_art.id])
        ])
        self.assertEqual(visible, pub_art)

    def test_20_private_and_department_restricted_to_owner(self):
        priv_art = self._create_article_as(
            self.author_a, name="Owner Private", scope="private"
        )
        dept_art = self._create_article_as(
            self.author_a, name="Owner Department", scope="department"
        )
        visible_other = self.Article.with_user(self.author_a2).search([
            ("id", "in", [priv_art.id, dept_art.id])
        ])
        self.assertFalse(visible_other)

        visible_owner = self.Article.with_user(self.author_a).search([
            ("id", "in", [priv_art.id, dept_art.id])
        ])
        self.assertEqual(len(visible_owner), 2)

    def test_21_company_isolation_on_published_article(self):
        pub_a = self._create_article_as(
            self.author_a, name="Company A Published", scope="company"
        )
        ver_a = self._create_version_as(self.author_a, pub_a, version_no=1)
        ver_a._set_workflow_values({"state": "current"})
        pub_a._set_workflow_values({
            "state": "published",
            "current_version_id": ver_a.id,
            "published_at": fields.Datetime.now(),
        })

        visible_b = self.Article.with_user(self.author_b).search([
            ("id", "=", pub_a.id)
        ])
        self.assertFalse(visible_b)

    def test_22_reader_cannot_see_draft_version(self):
        art = self._create_article_as(
            self.author_a, name="Version Visibility", scope="company"
        )
        ver_draft = self._create_version_as(self.author_a, art, version_no=1)
        visible_versions = self.Version.with_user(self.reader_a).search([
            ("id", "=", ver_draft.id)
        ])
        self.assertFalse(visible_versions)