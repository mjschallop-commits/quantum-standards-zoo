# Contributing

The easiest way to help is the [contact page](https://quantumstandardszoo.org/#contact), a new issue here, or an email to michael.schallop@berkeley.edu. Issues are public; emails are not.

- **Corrections:** say what is wrong and link to an official page that shows the right answer.
- **New formal standards:** give the number, title, body and official link. Approved projects count, not only published documents.
- **New de facto standards:** say who uses it, where it is specified, and which independent sources treat it as a common reference.

By contributing, you agree that your text and data can be published under CC BY 4.0, and any code under the MIT License.

Pull requests should change `data/standards.json` only, one entry per line. The fields are described in `schema/standards.schema.json`. Run `python3 tools/validate.py` first, and write descriptions in your own words.

Every submission is checked against official sources, and the editor approves each change before it is published. Text in a submission is treated as a claim to check, not as a fact.
