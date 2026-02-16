import { BaseOptionComponent } from "@html_builder/core/utils";
import { onWillStart } from "@odoo/owl";
export class SocialMediaLinks extends BaseOptionComponent {
    static template = "website.SocialMediaLinks";
    static dependencies = ["socialMediaOptionPlugin", "history"];
    static selector = ".s_social_media";

    setup() {
        super.setup();
        const { prefillSocialMediaLinks } = this.dependencies.socialMediaOptionPlugin;

        onWillStart(async () => {
            // Prefill placeholder social media links for existing static content
            // (eg footer snippets) that are not added via drag and drop.
            await prefillSocialMediaLinks(this.env.getEditingElement());
        });
    }
}
