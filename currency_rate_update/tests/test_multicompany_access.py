from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestProviderMultiCompany(TransactionCase):
    """The multi-company rule of providers survived the ir.access.csv conversion."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        eur = cls.env.ref("base.EUR")
        cls.company_a = cls.env["res.company"].create({"name": "Rates A", "currency_id": eur.id})
        cls.company_b = cls.env["res.company"].create({"name": "Rates B", "currency_id": eur.id})
        Provider = cls.env["res.currency.rate.provider"]
        cls.provider_a = Provider.create({"service": "ECB", "company_id": cls.company_a.id})
        cls.provider_b = Provider.create({"service": "ECB", "company_id": cls.company_b.id})
        cls.manager = new_test_user(
            cls.env,
            login="rates_manager_a",
            groups="account.group_account_manager",
            company_id=cls.company_a.id,
            company_ids=[(6, 0, [cls.company_a.id])],
        )

    def _visible(self):
        Provider = self.env["res.currency.rate.provider"].with_user(self.manager)
        Provider = Provider.with_context(allowed_company_ids=[self.company_a.id])
        return Provider.search([("id", "in", (self.provider_a + self.provider_b).ids)])

    def test_own_company_provider_is_visible(self):
        self.assertEqual(self._visible(), self.provider_a)

    def test_other_company_provider_is_hidden(self):
        self.assertNotIn(self.provider_b, self._visible())
