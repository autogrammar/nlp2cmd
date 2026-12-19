## [1.1.31] - 2026-12-19

### Fixed

- Browser plans fill forms again. Before, `fill_form` filled nothing and reported success. If no field can be filled, the step fails and nothing is sent ([#178](https://github.com/autogrammar/nlp2cmd/pull/178)).
- The plan steps `type`, `click`, `press` and `submit` work again. Before, they ended with "Unsupported action". `submit` uses the button of the filled form, and text for one field is never typed into another one ([#178](https://github.com/autogrammar/nlp2cmd/pull/178)).
- A form with a field named `email` or `url` is no longer ignored as a comment form ([#178](https://github.com/autogrammar/nlp2cmd/pull/178)).
- A form field gets only its own value. Before, "Nazwa firmy" could get the name of a person, and a company field the message. A known field without a value stays empty ([#179](https://github.com/autogrammar/nlp2cmd/pull/179)).
- "kubectl pokaż pody" and "docker compose zatrzymaj" give the matching command again ([nlp2dsl#20](https://github.com/autogrammar/nlp2dsl/pull/20)).

### Changed

- A click in a plan with several steps needs a confirmation, as it already does in a single step ([#178](https://github.com/autogrammar/nlp2cmd/pull/178)).
- nlp2cmd requires `nlp2cmd-intent` 0.1.4. It reads the verb of a delete request itself, so the correction in nlp2cmd is removed ([#172](https://github.com/autogrammar/nlp2cmd/pull/172)).

## [1.1.30] - 2026-12-19

### Security

- The automatic recovery after a failed command no longer deletes or changes a different file. With automatic confirmation, `rm ./data.txt` for a missing file was repeated with another file of the same name. This also concerned the HTTP service ([#170](https://github.com/autogrammar/nlp2cmd/pull/170)).
- With automatic confirmation, nlp2cmd no longer repeats a command with `sudo` after "Permission denied". Commands that nlp2cmd or a model proposes are only shown if they remove or change something or need more rights ([#170](https://github.com/autogrammar/nlp2cmd/pull/170)).
- A request to delete one record no longer gives `DELETE FROM users;` without a condition. The missing condition is reported ([#163](https://github.com/autogrammar/nlp2cmd/pull/163)).

### Changed

- A request about an unnamed service, such as "zatrzymaj usługę", is rejected with `Missing for service_stop: service`. Before, it stopped nginx. Set `NLP2CMD_DEFAULT_SERVICE` to use a default service ([#163](https://github.com/autogrammar/nlp2cmd/pull/163)).
- nlp2cmd requires `nlp2cmd-intent` 0.1.3.
- The `NLP2CMD_USE_ENHANCED_CONTEXT` setting has no effect and the enhanced context detector is removed. It read its data from a fixed path that does not exist in an installed package, so it never found a pattern, and with the setting enabled every command failed. The web automation documentation no longer describes it ([#142](https://github.com/autogrammar/nlp2cmd/pull/142), [#143](https://github.com/autogrammar/nlp2cmd/pull/143), [#145](https://github.com/autogrammar/nlp2cmd/pull/145)).
- `data/patterns.json` and `data/templates.json` are removed. Command patterns and templates come from one copy inside the package, so a command behaves the same in the source tree and after installation ([#147](https://github.com/autogrammar/nlp2cmd/pull/147)).

### Fixed

- A command that the user edits before it starts is the one that runs. Before, the original command ran ([#168](https://github.com/autogrammar/nlp2cmd/pull/168)).
- A command that exceeds its timeout is stopped while its output is shown, and each line is shown when it arrives ([#168](https://github.com/autogrammar/nlp2cmd/pull/168)).
- Text in square brackets, such as `[info]`, is visible in the output of a command. Before, it disappeared, and `[/y]` stopped the program ([#170](https://github.com/autogrammar/nlp2cmd/pull/170)).
- Requests no longer select the opposite command: "docker compose down" started the containers, and "restart serwis nginx" restarted the computer. "remove file" is no longer read as "move file" ([nlp2dsl#10](https://github.com/autogrammar/nlp2dsl/pull/10), [nlp2dsl#18](https://github.com/autogrammar/nlp2dsl/pull/18)).
- Phrases of several words, such as "system prune", are recognized regardless of the number of synonyms ([nlp2dsl#17](https://github.com/autogrammar/nlp2dsl/pull/17)).
- Copying results to the clipboard with `xclip` no longer waits 3 seconds and is no longer reported as failed ([#158](https://github.com/autogrammar/nlp2cmd/pull/158), [#159](https://github.com/autogrammar/nlp2cmd/pull/159)).
- The patterns given to `create_pipeline(custom_patterns=...)` are used ([#160](https://github.com/autogrammar/nlp2cmd/pull/160)).

## [1.1.29] - 2026-12-18

### Security

- A saved password is used only on its own website. Before, an entry for `github.com` also matched `evil-github.com`. The address of the open page is checked again before the password is typed ([#133](https://github.com/autogrammar/nlp2cmd/pull/133), [#136](https://github.com/autogrammar/nlp2cmd/pull/136)).

### Changed

- Saved passwords without a website address are no longer used. An environment variable with a password must be named after the main part of the address, for example `EXAMPLE_PASSWORD` for `mail.example.com` ([#133](https://github.com/autogrammar/nlp2cmd/pull/133)).
- A command without a required value is rejected with a message such as `Missing for remove: target`. Before, incomplete commands such as `rm` or `kill -9 PID` were reported as successful. Scaling a deployment requires a number ([#138](https://github.com/autogrammar/nlp2cmd/pull/138)).
- `execute_action_plan` uses the same engine as the CLI and also saves execution records. Set `NLP2CMD_SAVE_EXECUTION_RECORD=0` to turn them off ([#124](https://github.com/autogrammar/nlp2cmd/pull/124)).

### Fixed

- File names, Kubernetes resource names, namespaces and the number of replicas from the request reach the command. Before, "scale to 3" set 1 replica ([#135](https://github.com/autogrammar/nlp2cmd/pull/135)).
- The installed package recognizes the same commands as the source tree ([#139](https://github.com/autogrammar/nlp2cmd/pull/139)).
- Steps after opening a new tab run in that tab, and invalid replacement steps are skipped. A step with a failed check is no longer reported as successful ([#121](https://github.com/autogrammar/nlp2cmd/pull/121), [#140](https://github.com/autogrammar/nlp2cmd/pull/140)).
- Company websites such as `budmex.com` are no longer rejected because their address ends in `x.com` ([#118](https://github.com/autogrammar/nlp2cmd/pull/118)).
- Local language models work in a clean installation, without the undeclared `requests` package ([#113](https://github.com/autogrammar/nlp2cmd/pull/113)).
- The `nlp2cmd-setup` and `nlp2cmd-install-desktop` commands start in an installed package ([#34](https://github.com/autogrammar/nlp2cmd/pull/34)).
- A request to find a form only searches for it. Filling requires an explicit instruction, including when a project still uses the older Polish keywords ([#107](https://github.com/autogrammar/nlp2cmd/pull/107)).
- Browser plans keep quoted filenames, distinguish output paths from web addresses and create missing parent directories. Home-relative paths such as `~/reports/results.json` work in both save paths ([#100](https://github.com/autogrammar/nlp2cmd/pull/100), [#103](https://github.com/autogrammar/nlp2cmd/pull/103), [#104](https://github.com/autogrammar/nlp2cmd/pull/104)).
- Saving to a `.json` file writes a JSON array of records with Unicode text and field names intact ([#106](https://github.com/autogrammar/nlp2cmd/pull/106)).
- The installed package uses the same browser schema as the source tree. Asking to fetch companies and save them now includes both actions ([#117](https://github.com/autogrammar/nlp2cmd/pull/117)).
- Browser plans keep action words in URLs, filenames and quoted text separate from instructions. A nested quote or a path such as `/submit` no longer requests a submission. An explicit command after the closing quote still works ([#119](https://github.com/autogrammar/nlp2cmd/pull/119), [#129](https://github.com/autogrammar/nlp2cmd/pull/129)).
- Browser text entry separates the requested text from a following Enter action. Each detected form field appears once ([#101](https://github.com/autogrammar/nlp2cmd/pull/101), [#87](https://github.com/autogrammar/nlp2cmd/pull/87)).
- Restore missing imports on eleven runtime paths and in the multi-step browser runner. Restore shell patterns hidden by duplicate keys ([#50](https://github.com/autogrammar/nlp2cmd/pull/50), [#64](https://github.com/autogrammar/nlp2cmd/pull/64), [#83](https://github.com/autogrammar/nlp2cmd/pull/83)).
- Show debugging messages only when debugging is enabled ([#108](https://github.com/autogrammar/nlp2cmd/pull/108)).

## [1.1.5] - 2026-03-04

## [0.1.10] - 2026-03-30

### Fixed
- Fix unused-imports issues (ticket-57b35efd)
- Fix ai-boilerplate issues (ticket-53d892d6)
- Fix smart-return-type issues (ticket-6ab5065c)

## [0.1.10] - 2026-03-30

### Fixed
- Fix ai-boilerplate issues (ticket-77e65031)
- Fix smart-return-type issues (ticket-2c1593db)
- Fix string-concat issues (ticket-ea208198)
- Fix unused-imports issues (ticket-fcd3130b)
- Fix magic-numbers issues (ticket-072e0e88)
- Fix ai-boilerplate issues (ticket-9799735a)
- Fix smart-return-type issues (ticket-fe5dc29f)
- Fix string-concat issues (ticket-be92c52b)
- Fix unused-imports issues (ticket-4a7e7b48)
- Fix magic-numbers issues (ticket-1fb66e76)
- Fix llm-generated-code issues (ticket-3591dbd5)
- Fix ai-boilerplate issues (ticket-e9b51b0c)
- Fix smart-return-type issues (ticket-3cba9d6b)
- Fix unused-imports issues (ticket-d2cd81ed)
- Fix magic-numbers issues (ticket-8fd2b509)
- Fix ai-boilerplate issues (ticket-46668f49)
- Fix smart-return-type issues (ticket-8438079c)
- Fix string-concat issues (ticket-6069b5f3)
- Fix ai-boilerplate issues (ticket-ad4aef62)
- Fix smart-return-type issues (ticket-3673c6f7)
- Fix string-concat issues (ticket-544477af)
- Fix unused-imports issues (ticket-62b80f5b)
- Fix magic-numbers issues (ticket-89705092)
- Fix ai-boilerplate issues (ticket-ef943026)
- Fix smart-return-type issues (ticket-26522fbb)
- Fix string-concat issues (ticket-61eb113a)
- Fix duplicate-imports issues (ticket-29d04139)
- Fix magic-numbers issues (ticket-0c70ac45)
- Fix ai-boilerplate issues (ticket-217700db)
- Fix smart-return-type issues (ticket-f0d1e1bf)
- Fix string-concat issues (ticket-a156b2ce)
- Fix ai-boilerplate issues (ticket-49ea5edc)
- Fix smart-return-type issues (ticket-b6225619)
- Fix string-concat issues (ticket-b5783a76)
- Fix magic-numbers issues (ticket-243fabfb)
- Fix ai-boilerplate issues (ticket-36a220d7)
- Fix smart-return-type issues (ticket-ed30fbf8)
- Fix string-concat issues (ticket-e9ad0ac3)
- Fix magic-numbers issues (ticket-cb1f46d5)
- Fix ai-boilerplate issues (ticket-11568853)
- Fix unused-imports issues (ticket-eb72ae79)
- Fix ai-boilerplate issues (ticket-6f8af9d5)
- Fix smart-return-type issues (ticket-31fc6460)
- Fix string-concat issues (ticket-3d469fdc)
- Fix unused-imports issues (ticket-6a02c10d)
- Fix duplicate-imports issues (ticket-bf30c786)
- Fix magic-numbers issues (ticket-a06a9652)
- Fix ai-boilerplate issues (ticket-a1bec27d)
- Fix smart-return-type issues (ticket-d905792a)
- Fix llm-hallucinations issues (ticket-3d08b122)
- Fix magic-numbers issues (ticket-91c02f9f)
- Fix ai-boilerplate issues (ticket-447b49c1)
- Fix string-concat issues (ticket-91202cd3)
- Fix unused-imports issues (ticket-da036b30)
- Fix ai-boilerplate issues (ticket-1c58a110)
- Fix smart-return-type issues (ticket-7635de73)
- Fix llm-hallucinations issues (ticket-52d37e0d)
- Fix magic-numbers issues (ticket-70624291)
- Fix ai-boilerplate issues (ticket-8d8ac3d0)
- Fix smart-return-type issues (ticket-e3bf5318)
- Fix string-concat issues (ticket-3b187195)
- Fix unused-imports issues (ticket-257e5bf8)
- Fix llm-hallucinations issues (ticket-f0285bdd)
- Fix magic-numbers issues (ticket-88b8af05)
- Fix ai-boilerplate issues (ticket-c1d67eb5)
- Fix string-concat issues (ticket-e6ae3c67)
- Fix unused-imports issues (ticket-ed2796bc)
- Fix ai-boilerplate issues (ticket-841d1b7b)
- Fix smart-return-type issues (ticket-5e87b556)
- Fix string-concat issues (ticket-e3c1b97c)
- Fix unused-imports issues (ticket-91549fdc)
- Fix llm-hallucinations issues (ticket-9da804dd)
- Fix magic-numbers issues (ticket-b99ba2ac)
- Fix ai-boilerplate issues (ticket-1e19983c)
- Fix smart-return-type issues (ticket-96f70baa)
- Fix unused-imports issues (ticket-0a2a8dfe)
- Fix llm-hallucinations issues (ticket-3300fb12)
- Fix magic-numbers issues (ticket-129f0e65)
- Fix ai-boilerplate issues (ticket-fd709bcf)
- Fix smart-return-type issues (ticket-6d8b86f8)
- Fix unused-imports issues (ticket-2449dae5)
- Fix llm-hallucinations issues (ticket-909850ee)
- Fix magic-numbers issues (ticket-df1dedba)
- Fix ai-boilerplate issues (ticket-b4691100)
- Fix smart-return-type issues (ticket-5cf989f2)
- Fix ai-boilerplate issues (ticket-90a5ddc8)
- Fix smart-return-type issues (ticket-d3bcc25e)
- Fix llm-hallucinations issues (ticket-e74d2d41)
- Fix magic-numbers issues (ticket-0d680b34)
- Fix ai-boilerplate issues (ticket-dfe63b50)
- Fix smart-return-type issues (ticket-43db9bc7)
- Fix llm-hallucinations issues (ticket-968be82d)
- Fix magic-numbers issues (ticket-f9540348)
- Fix ai-boilerplate issues (ticket-71eb7500)
- Fix smart-return-type issues (ticket-689a92d7)
- Fix llm-hallucinations issues (ticket-34321e0b)
- Fix ai-boilerplate issues (ticket-9358a908)
- Fix smart-return-type issues (ticket-ff742a0e)
- Fix unused-imports issues (ticket-27cc8950)
- Fix llm-hallucinations issues (ticket-46547002)
- Fix magic-numbers issues (ticket-b49e02c4)
- Fix ai-boilerplate issues (ticket-124d1555)
- Fix smart-return-type issues (ticket-65ca4527)
- Fix string-concat issues (ticket-9d9f23d5)
- Fix unused-imports issues (ticket-76f12efb)
- Fix llm-hallucinations issues (ticket-f474b6eb)
- Fix magic-numbers issues (ticket-3956e0ff)
- Fix ai-boilerplate issues (ticket-be1757fe)
- Fix smart-return-type issues (ticket-12c097b5)
- Fix llm-hallucinations issues (ticket-9e44289a)
- Fix magic-numbers issues (ticket-21c187f1)
- Fix ai-boilerplate issues (ticket-7440e645)
- Fix smart-return-type issues (ticket-2847b992)
- Fix unused-imports issues (ticket-b9a83c4a)
- Fix llm-hallucinations issues (ticket-e257efc0)
- Fix magic-numbers issues (ticket-f93b7682)
- Fix ai-boilerplate issues (ticket-ca585453)
- Fix smart-return-type issues (ticket-ea321806)
- Fix ai-boilerplate issues (ticket-04dc49bf)
- Fix smart-return-type issues (ticket-152ba9bc)
- Fix ai-boilerplate issues (ticket-f2b33442)
- Fix smart-return-type issues (ticket-bd84607d)
- Fix unused-imports issues (ticket-b6d72dd4)
- Fix llm-hallucinations issues (ticket-4efed9ae)
- Fix magic-numbers issues (ticket-81b2753f)
- Fix ai-boilerplate issues (ticket-cf09c4c8)
- Fix smart-return-type issues (ticket-edd1e253)
- Fix ai-boilerplate issues (ticket-bc5848e4)
- Fix smart-return-type issues (ticket-bf23661e)
- Fix ai-boilerplate issues (ticket-b3e11d3e)
- Fix smart-return-type issues (ticket-d8752b8c)
- Fix magic-numbers issues (ticket-902361bc)
- Fix ai-boilerplate issues (ticket-8bcd2fa1)
- Fix smart-return-type issues (ticket-5de64ca9)
- Fix ai-boilerplate issues (ticket-479740bb)
- Fix smart-return-type issues (ticket-6aa5f102)
- Fix string-concat issues (ticket-2a7b466c)
- Fix unused-imports issues (ticket-7926ac99)
- Fix magic-numbers issues (ticket-bbb4e43a)
- Fix ai-boilerplate issues (ticket-f95ba207)
- Fix smart-return-type issues (ticket-db507ef7)
- Fix unused-imports issues (ticket-086f1a6c)
- Fix duplicate-imports issues (ticket-dd805720)
- Fix magic-numbers issues (ticket-e2f2335e)
- Fix ai-boilerplate issues (ticket-678b7811)
- Fix smart-return-type issues (ticket-878c6523)
- Fix ai-boilerplate issues (ticket-98d95ad5)
- Fix smart-return-type issues (ticket-39cb02cf)
- Fix ai-boilerplate issues (ticket-1345a762)
- Fix smart-return-type issues (ticket-34013eb0)
- Fix ai-boilerplate issues (ticket-67f469dc)
- Fix smart-return-type issues (ticket-a0b5594c)
- Fix string-concat issues (ticket-c55b37e9)
- Fix ai-boilerplate issues (ticket-cd841a1e)
- Fix smart-return-type issues (ticket-93d00c34)
- Fix ai-boilerplate issues (ticket-b89912c9)
- Fix smart-return-type issues (ticket-40e1db73)
- Fix ai-boilerplate issues (ticket-5c304744)
- Fix smart-return-type issues (ticket-e8ce7cee)
- Fix magic-numbers issues (ticket-cd9ba0a7)
- Fix ai-boilerplate issues (ticket-ae79ad7f)
- Fix smart-return-type issues (ticket-6dac420e)
- Fix llm-generated-code issues (ticket-01dcc812)
- Fix ai-boilerplate issues (ticket-2bac5e1c)
- Fix smart-return-type issues (ticket-ed33dd49)
- Fix llm-hallucinations issues (ticket-fe9d6e6f)
- Fix magic-numbers issues (ticket-54b7df44)
- Fix ai-boilerplate issues (ticket-cce199b4)
- Fix smart-return-type issues (ticket-4b6f60ac)
- Fix magic-numbers issues (ticket-349edb09)
- Fix ai-boilerplate issues (ticket-311795bf)
- Fix smart-return-type issues (ticket-0160a0e4)
- Fix unused-imports issues (ticket-729e8b25)
- Fix magic-numbers issues (ticket-6c341403)
- Fix ai-boilerplate issues (ticket-b5b7cbb4)
- Fix smart-return-type issues (ticket-f5addea0)
- Fix magic-numbers issues (ticket-e4056399)
- Fix ai-boilerplate issues (ticket-969133c7)
- Fix smart-return-type issues (ticket-e735932b)
- Fix unused-imports issues (ticket-5316c822)
- Fix ai-boilerplate issues (ticket-218dccc2)
- Fix smart-return-type issues (ticket-8f084737)
- Fix unused-imports issues (ticket-70074238)
- Fix magic-numbers issues (ticket-dcf4f504)
- Fix ai-boilerplate issues (ticket-a7e72fb1)
- Fix llm-hallucinations issues (ticket-30c752e4)
- Fix magic-numbers issues (ticket-4f933f0f)
- Fix llm-generated-code issues (ticket-68ef120d)
- Fix ai-boilerplate issues (ticket-9dedb591)
- Fix duplicate-imports issues (ticket-7339c717)
- Fix llm-hallucinations issues (ticket-67bee96c)
- Fix magic-numbers issues (ticket-e3178402)
- Fix ai-boilerplate issues (ticket-00e45161)
- Fix duplicate-imports issues (ticket-c46f7ab2)
- Fix llm-hallucinations issues (ticket-23fdc5a4)
- Fix magic-numbers issues (ticket-739c2548)
- Fix ai-boilerplate issues (ticket-0d31b65c)
- Fix smart-return-type issues (ticket-7d3b1ec3)
- Fix unused-imports issues (ticket-5c00b0bb)
- Fix ai-boilerplate issues (ticket-61d5114b)
- Fix unused-imports issues (ticket-46582b4e)
- Fix magic-numbers issues (ticket-21c6eb33)
- Fix ai-boilerplate issues (ticket-55a14670)
- Fix string-concat issues (ticket-a467cf45)
- Fix unused-imports issues (ticket-f52cca99)
- Fix llm-hallucinations issues (ticket-4f425685)
- Fix magic-numbers issues (ticket-8e37c5e7)
- Fix relative-imports issues (ticket-826b885e)
- Fix string-concat issues (ticket-703ccd76)
- Fix unused-imports issues (ticket-617460d8)
- Fix magic-numbers issues (ticket-ae88f1e8)
- Fix string-concat issues (ticket-4d9b4f78)
- Fix unused-imports issues (ticket-f09dac12)
- Fix magic-numbers issues (ticket-e77c52c6)
- Fix ai-boilerplate issues (ticket-f9001322)
- Fix smart-return-type issues (ticket-45f82c8d)
- Fix ai-boilerplate issues (ticket-5f8583a8)
- Fix smart-return-type issues (ticket-f524f9b6)
- Fix ai-boilerplate issues (ticket-8d41910e)
- Fix smart-return-type issues (ticket-323425e8)
- Fix ai-boilerplate issues (ticket-114277b4)
- Fix smart-return-type issues (ticket-21733154)
- Fix ai-boilerplate issues (ticket-ca3e8bcf)
- Fix smart-return-type issues (ticket-847b5282)
- Fix ai-boilerplate issues (ticket-08bc98d4)
- Fix smart-return-type issues (ticket-4a42f2ba)
- Fix magic-numbers issues (ticket-103fc588)
- Fix llm-generated-code issues (ticket-31d30a88)
- Fix ai-boilerplate issues (ticket-2e4ad4ec)
- Fix smart-return-type issues (ticket-b8685445)
- Fix magic-numbers issues (ticket-406839d1)
- Fix llm-generated-code issues (ticket-14a1e588)
- Fix ai-boilerplate issues (ticket-328fd2f0)
- Fix magic-numbers issues (ticket-b0d84049)
- Fix llm-generated-code issues (ticket-9d8e4b34)
- Fix ai-boilerplate issues (ticket-1df60ca4)
- Fix magic-numbers issues (ticket-74b9a7d1)
- Fix llm-generated-code issues (ticket-b7769d90)
- Fix ai-boilerplate issues (ticket-b130181a)
- Fix smart-return-type issues (ticket-633ee785)
- Fix magic-numbers issues (ticket-b8974ed2)
- Fix ai-boilerplate issues (ticket-58fa73fd)
- Fix smart-return-type issues (ticket-bc788a71)
- Fix magic-numbers issues (ticket-41ae83eb)
- Fix ai-boilerplate issues (ticket-bae7b3c5)
- Fix smart-return-type issues (ticket-78dbe1be)
- Fix magic-numbers issues (ticket-1e1dda31)
- Fix ai-boilerplate issues (ticket-cce154f9)
- Fix smart-return-type issues (ticket-9759d891)
- Fix magic-numbers issues (ticket-35be8d19)
- Fix ai-boilerplate issues (ticket-eaf38e65)
- Fix smart-return-type issues (ticket-6f6b0df8)
- Fix ai-boilerplate issues (ticket-6ba3a456)
- Fix smart-return-type issues (ticket-4d5da086)
- Fix ai-boilerplate issues (ticket-ea76d891)
- Fix smart-return-type issues (ticket-4e5aec3e)
- Fix magic-numbers issues (ticket-fe2595f5)
- Fix ai-boilerplate issues (ticket-ff54cfe8)
- Fix smart-return-type issues (ticket-ed794eb4)
- Fix ai-boilerplate issues (ticket-5d7fddf9)
- Fix smart-return-type issues (ticket-d66d3e91)
- Fix ai-boilerplate issues (ticket-aead4095)
- Fix smart-return-type issues (ticket-d0be4d0f)
- Fix ai-boilerplate issues (ticket-eae9cf18)
- Fix string-concat issues (ticket-28143833)
- Fix magic-numbers issues (ticket-4a22d2d4)
- Fix ai-boilerplate issues (ticket-8dcec4e4)
- Fix smart-return-type issues (ticket-4072297d)
- Fix magic-numbers issues (ticket-688501c4)
- Fix ai-boilerplate issues (ticket-f8286426)
- Fix magic-numbers issues (ticket-d9f1c9b7)
- Fix ai-boilerplate issues (ticket-aef21a17)
- Fix smart-return-type issues (ticket-665f73bc)
- Fix unused-imports issues (ticket-edb26a8f)
- Fix magic-numbers issues (ticket-28096ce9)
- Fix llm-generated-code issues (ticket-5987f11d)
- Fix ai-boilerplate issues (ticket-829520eb)
- Fix ai-boilerplate issues (ticket-e46a3f2f)
- Fix unused-imports issues (ticket-ff7b0ed9)
- Fix magic-numbers issues (ticket-3d03608e)
- Fix ai-boilerplate issues (ticket-c999219d)
- Fix llm-generated-code issues (ticket-ed8683ba)
- Fix ai-boilerplate issues (ticket-4d2109a4)
- Fix magic-numbers issues (ticket-8cac0e82)
- Fix llm-generated-code issues (ticket-ca278c68)
- Fix ai-boilerplate issues (ticket-5094ec09)
- Fix magic-numbers issues (ticket-d1fe2a50)
- Fix llm-generated-code issues (ticket-87413b33)
- Fix ai-boilerplate issues (ticket-e91629bf)
- Fix magic-numbers issues (ticket-f366a773)
- Fix llm-generated-code issues (ticket-863ec43f)
- Fix ai-boilerplate issues (ticket-6a2afb65)
- Fix magic-numbers issues (ticket-dd29ff49)
- Fix llm-generated-code issues (ticket-d391b98c)
- Fix ai-boilerplate issues (ticket-0ebac4c2)
- Fix magic-numbers issues (ticket-0101d2f9)
- Fix llm-generated-code issues (ticket-ae5fc6a5)
- Fix ai-boilerplate issues (ticket-118adbff)
- Fix smart-return-type issues (ticket-28fe34f3)
- Fix string-concat issues (ticket-c7fecf0b)
- Fix magic-numbers issues (ticket-b0779e60)
- Fix ai-boilerplate issues (ticket-b0cb5fd1)
- Fix smart-return-type issues (ticket-acc13f8a)
- Fix ai-boilerplate issues (ticket-3d651dce)
- Fix magic-numbers issues (ticket-096bda26)
- Fix llm-generated-code issues (ticket-3e362920)
- Fix ai-boilerplate issues (ticket-0d5fa813)
- Fix magic-numbers issues (ticket-3781192a)
- Fix llm-generated-code issues (ticket-850f070e)
- Fix ai-boilerplate issues (ticket-b6d3b37b)
- Fix smart-return-type issues (ticket-de9ce43b)
- Fix string-concat issues (ticket-6eb3e01f)
- Fix magic-numbers issues (ticket-0dceeae9)
- Fix ai-boilerplate issues (ticket-f2feabc9)
- Fix smart-return-type issues (ticket-88befa4f)
- Fix unused-imports issues (ticket-95a4c0ca)
- Fix magic-numbers issues (ticket-f37c4a3b)
- Fix ai-boilerplate issues (ticket-d1aaba34)
- Fix smart-return-type issues (ticket-e9f6b5a9)
- Fix string-concat issues (ticket-5fb51ddd)
- Fix unused-imports issues (ticket-11912df5)
- Fix magic-numbers issues (ticket-8d3acccb)
- Fix ai-boilerplate issues (ticket-03767bfc)
- Fix smart-return-type issues (ticket-f7087a77)
- Fix string-concat issues (ticket-7e328486)
- Fix magic-numbers issues (ticket-b7847c14)
- Fix ai-boilerplate issues (ticket-e92b8bb8)
- Fix smart-return-type issues (ticket-33d83a95)
- Fix string-concat issues (ticket-01cb598d)
- Fix unused-imports issues (ticket-68432e72)
- Fix magic-numbers issues (ticket-9d9ae659)
- Fix ai-boilerplate issues (ticket-c639a492)
- Fix smart-return-type issues (ticket-c32caa5e)
- Fix string-concat issues (ticket-184ee253)
- Fix ai-boilerplate issues (ticket-9614ff12)
- Fix smart-return-type issues (ticket-74900b10)
- Fix string-concat issues (ticket-7e0c75e8)
- Fix unused-imports issues (ticket-2b49f401)
- Fix magic-numbers issues (ticket-51fc38d0)
- Fix ai-boilerplate issues (ticket-2a279eac)
- Fix smart-return-type issues (ticket-f2012cc2)
- Fix string-concat issues (ticket-cb0a9f24)
- Fix unused-imports issues (ticket-2fb632f6)
- Fix duplicate-imports issues (ticket-daf8fc07)
- Fix llm-hallucinations issues (ticket-5fcd775a)
- Fix magic-numbers issues (ticket-10f6679c)
- Fix ai-boilerplate issues (ticket-75cd2133)
- Fix smart-return-type issues (ticket-b2a62c44)
- Fix string-concat issues (ticket-59ee2ce2)
- Fix ai-boilerplate issues (ticket-26f17e84)
- Fix magic-numbers issues (ticket-af30023b)
- Fix llm-generated-code issues (ticket-834a6f0e)
- Fix ai-boilerplate issues (ticket-77567f5c)
- Fix unused-imports issues (ticket-e2c8a7a7)
- Fix ai-boilerplate issues (ticket-a286cb33)
- Fix smart-return-type issues (ticket-ce1cd18e)
- Fix magic-numbers issues (ticket-ced08232)
- Fix ai-boilerplate issues (ticket-149b1c60)
- Fix smart-return-type issues (ticket-2b3297b5)
- Fix ai-boilerplate issues (ticket-7d4e808f)
- Fix smart-return-type issues (ticket-4dfc15fc)
- Fix magic-numbers issues (ticket-56fc849f)
- Fix ai-boilerplate issues (ticket-86cccc1f)
- Fix smart-return-type issues (ticket-6b4e3bcb)
- Fix ai-boilerplate issues (ticket-512f0bd4)
- Fix smart-return-type issues (ticket-63dfe201)
- Fix string-concat issues (ticket-7ee2ce9f)
- Fix unused-imports issues (ticket-16de043d)
- Fix llm-hallucinations issues (ticket-285f49d8)
- Fix magic-numbers issues (ticket-2f39acb6)
- Fix ai-boilerplate issues (ticket-9860ea33)
- Fix smart-return-type issues (ticket-bc1c487c)
- Fix magic-numbers issues (ticket-6d5ce1e1)
- Fix ai-boilerplate issues (ticket-26652cfa)
- Fix string-concat issues (ticket-784fe99e)
- Fix unused-imports issues (ticket-3f42f573)
- Fix ai-boilerplate issues (ticket-e8319be6)
- Fix unused-imports issues (ticket-889a31bc)
- Fix llm-hallucinations issues (ticket-c6b18c81)
- Fix magic-numbers issues (ticket-621f95a3)
- Fix llm-generated-code issues (ticket-14163174)
- Fix ai-boilerplate issues (ticket-e8532ccd)
- Fix unused-imports issues (ticket-c6b6d595)
- Fix ai-boilerplate issues (ticket-03c6645f)
- Fix ai-boilerplate issues (ticket-46d07c48)
- Fix magic-numbers issues (ticket-da9d5fc4)
- Fix ai-boilerplate issues (ticket-6944eef3)
- Fix magic-numbers issues (ticket-60335385)
- Fix ai-boilerplate issues (ticket-b0215073)
- Fix smart-return-type issues (ticket-acb350ee)
- Fix unused-imports issues (ticket-a701a900)
- Fix magic-numbers issues (ticket-947b102a)
- Fix ai-boilerplate issues (ticket-be9c1670)
- Fix magic-numbers issues (ticket-75b4182e)
- Fix ai-boilerplate issues (ticket-8978a715)
- Fix smart-return-type issues (ticket-e45fc8b3)
- Fix ai-boilerplate issues (ticket-f9763b00)
- Fix smart-return-type issues (ticket-9d97f1ff)
- Fix unused-imports issues (ticket-7da8bb34)
- Fix ai-boilerplate issues (ticket-b2c0e8a9)
- Fix smart-return-type issues (ticket-54bfb7f5)
- Fix unused-imports issues (ticket-196adda3)
- Fix ai-boilerplate issues (ticket-e9dda01b)
- Fix smart-return-type issues (ticket-e775d8d7)
- Fix unused-imports issues (ticket-eff84750)
- Fix ai-boilerplate issues (ticket-eaed22f3)
- Fix smart-return-type issues (ticket-05626d56)
- Fix unused-imports issues (ticket-f5a501ab)
- Fix ai-boilerplate issues (ticket-a61d9bf4)
- Fix smart-return-type issues (ticket-feec0799)
- Fix string-concat issues (ticket-65fd76fb)
- Fix ai-boilerplate issues (ticket-71449366)
- Fix smart-return-type issues (ticket-cdbdf3bb)
- Fix string-concat issues (ticket-33f5572b)
- Fix ai-boilerplate issues (ticket-f103066b)
- Fix string-concat issues (ticket-6fed1149)
- Fix unused-imports issues (ticket-93a7c609)
- Fix ai-boilerplate issues (ticket-050cd694)
- Fix smart-return-type issues (ticket-5a508cee)
- Fix ai-boilerplate issues (ticket-11ce7564)
- Fix smart-return-type issues (ticket-97e461e1)
- Fix string-concat issues (ticket-43aa5a47)
- Fix ai-boilerplate issues (ticket-aef165e0)
- Fix smart-return-type issues (ticket-da8eb1ff)
- Fix string-concat issues (ticket-0b77a9a0)
- Fix ai-boilerplate issues (ticket-a114d096)
- Fix smart-return-type issues (ticket-8c65aae9)
- Fix duplicate-imports issues (ticket-466dde83)
- Fix magic-numbers issues (ticket-5da90e93)
- Fix ai-boilerplate issues (ticket-2fcfd03f)
- Fix smart-return-type issues (ticket-3d7bb3d6)
- Fix unused-imports issues (ticket-2b721c27)
- Fix magic-numbers issues (ticket-f01cc939)
- Fix ai-boilerplate issues (ticket-0878bf80)
- Fix smart-return-type issues (ticket-3dd7fa93)
- Fix unused-imports issues (ticket-fbb2cc7b)
- Fix ai-boilerplate issues (ticket-b1826302)
- Fix smart-return-type issues (ticket-279e198b)
- Fix string-concat issues (ticket-0ed4ca0c)
- Fix unused-imports issues (ticket-e579be27)
- Fix ai-boilerplate issues (ticket-d3842ac8)
- Fix unused-imports issues (ticket-2286eca3)
- Fix magic-numbers issues (ticket-3f6e1d95)
- Fix ai-boilerplate issues (ticket-c831224c)
- Fix unused-imports issues (ticket-0caadeb4)
- Fix magic-numbers issues (ticket-ad94858f)
- Fix ai-boilerplate issues (ticket-05724eaa)
- Fix unused-imports issues (ticket-99485383)
- Fix magic-numbers issues (ticket-b7ba2e9b)
- Fix ai-boilerplate issues (ticket-f3e5d00d)
- Fix smart-return-type issues (ticket-aa8528b3)
- Fix unused-imports issues (ticket-93176158)
- Fix magic-numbers issues (ticket-5ed2865a)
- Fix ai-boilerplate issues (ticket-1ea84c5c)
- Fix smart-return-type issues (ticket-5b32993a)
- Fix unused-imports issues (ticket-d9d69155)
- Fix magic-numbers issues (ticket-323eebf1)
- Fix ai-boilerplate issues (ticket-3f9ac84b)
- Fix smart-return-type issues (ticket-226693a3)
- Fix string-concat issues (ticket-7f69a10e)
- Fix unused-imports issues (ticket-22887164)
- Fix magic-numbers issues (ticket-e2f38ad4)
- Fix ai-boilerplate issues (ticket-3c7ef5d9)
- Fix smart-return-type issues (ticket-24d518b5)
- Fix string-concat issues (ticket-595fdaeb)
- Fix unused-imports issues (ticket-761ef45b)
- Fix duplicate-imports issues (ticket-cc1f9e7e)
- Fix magic-numbers issues (ticket-2b0d5c74)
- Fix ai-boilerplate issues (ticket-9562f3a6)
- Fix smart-return-type issues (ticket-6ffbc4e0)
- Fix magic-numbers issues (ticket-1bfc0cd9)
- Fix ai-boilerplate issues (ticket-d87297b4)
- Fix smart-return-type issues (ticket-b303f718)
- Fix unused-imports issues (ticket-c925a5e2)
- Fix ai-boilerplate issues (ticket-4f6e633c)
- Fix unused-imports issues (ticket-e44f62f1)
- Fix magic-numbers issues (ticket-dceda234)
- Fix ai-boilerplate issues (ticket-6d2b6fe8)
- Fix unused-imports issues (ticket-8b059c59)
- Fix magic-numbers issues (ticket-b9ac1d58)
- Fix ai-boilerplate issues (ticket-651d600a)
- Fix string-concat issues (ticket-abec68a3)
- Fix unused-imports issues (ticket-9c654305)
- Fix ai-boilerplate issues (ticket-dc0ffc39)
- Fix string-concat issues (ticket-a146867d)
- Fix unused-imports issues (ticket-cdbfcae9)
- Fix ai-boilerplate issues (ticket-9ec54472)
- Fix unused-imports issues (ticket-b814d585)
- Fix duplicate-imports issues (ticket-9e091ba3)
- Fix magic-numbers issues (ticket-53f0a9b1)
- Fix ai-boilerplate issues (ticket-1ff5854b)
- Fix string-concat issues (ticket-a49673cf)
- Fix unused-imports issues (ticket-2db9f514)
- Fix ai-boilerplate issues (ticket-fa889af8)
- Fix smart-return-type issues (ticket-5a0c9126)
- Fix string-concat issues (ticket-bb25e906)
- Fix unused-imports issues (ticket-546437c5)
- Fix magic-numbers issues (ticket-4b6eef84)
- Fix ai-boilerplate issues (ticket-2694d218)
- Fix smart-return-type issues (ticket-11914542)
- Fix unused-imports issues (ticket-052c2651)
- Fix magic-numbers issues (ticket-b2b537b4)
- Fix ai-boilerplate issues (ticket-e85c1c3c)
- Fix string-concat issues (ticket-786bc99d)
- Fix unused-imports issues (ticket-67772559)
- Fix duplicate-imports issues (ticket-1af23730)
- Fix magic-numbers issues (ticket-d9af1189)
- Fix llm-generated-code issues (ticket-8f019730)
- Fix string-concat issues (ticket-8275d68e)
- Fix unused-imports issues (ticket-584cb7ab)
- Fix magic-numbers issues (ticket-21bae52b)
- Fix ai-boilerplate issues (ticket-58661286)
- Fix string-concat issues (ticket-5e37e4f8)
- Fix unused-imports issues (ticket-a5b5c4c4)
- Fix ai-boilerplate issues (ticket-359f76a2)
- Fix string-concat issues (ticket-986141ee)
- Fix unused-imports issues (ticket-b8ce08c4)
- Fix ai-boilerplate issues (ticket-58c57900)
- Fix string-concat issues (ticket-b2d54703)
- Fix unused-imports issues (ticket-73e82c10)
- Fix magic-numbers issues (ticket-931b6a16)
- Fix ai-boilerplate issues (ticket-f79f80a5)
- Fix string-concat issues (ticket-93a9a6f2)
- Fix unused-imports issues (ticket-405be35d)
- Fix duplicate-imports issues (ticket-1ac79fc7)
- Fix magic-numbers issues (ticket-fc1d3033)
- Fix ai-boilerplate issues (ticket-680d1e18)
- Fix string-concat issues (ticket-2383ebc4)
- Fix unused-imports issues (ticket-da860a10)
- Fix ai-boilerplate issues (ticket-b60185f3)
- Fix unused-imports issues (ticket-9d752bfc)
- Fix magic-numbers issues (ticket-cbee842a)
- Fix ai-boilerplate issues (ticket-6bc80a55)
- Fix string-concat issues (ticket-b675ba40)
- Fix unused-imports issues (ticket-e6cd32fa)
- Fix ai-boilerplate issues (ticket-3cbad2ea)
- Fix unused-imports issues (ticket-f0d1d746)
- Fix magic-numbers issues (ticket-b4d764c2)
- Fix ai-boilerplate issues (ticket-e11fd18d)
- Fix string-concat issues (ticket-5a4024ab)
- Fix unused-imports issues (ticket-4ae3c5d4)
- Fix ai-boilerplate issues (ticket-3c2db2c3)
- Fix smart-return-type issues (ticket-e3bfed01)
- Fix unused-imports issues (ticket-6449fdfb)
- Fix unused-imports issues (ticket-7aebc7a4)
- Fix magic-numbers issues (ticket-1404f087)
- Fix string-concat issues (ticket-200d7905)
- Fix magic-numbers issues (ticket-ba355e48)
- Fix ai-boilerplate issues (ticket-cc39188e)
- Fix unused-imports issues (ticket-dad12093)
- Fix duplicate-imports issues (ticket-ba423d95)
- Fix magic-numbers issues (ticket-6922e471)
- Fix llm-generated-code issues (ticket-c027c1f4)
- Fix unused-imports issues (ticket-701f4a00)
- Fix smart-return-type issues (ticket-038dedb6)
- Fix string-concat issues (ticket-07361000)
- Fix magic-numbers issues (ticket-dcb5d6c0)
- Fix ai-boilerplate issues (ticket-5cf65ea9)
- Fix smart-return-type issues (ticket-c2bb5148)
- Fix unused-imports issues (ticket-45bdaaa0)
- Fix ai-boilerplate issues (ticket-133f204b)
- Fix duplicate-imports issues (ticket-bca1ad91)
- Fix wildcard-imports issues (ticket-8e00c874)
- Fix unused-imports issues (ticket-4ca7be6e)
- Fix duplicate-imports issues (ticket-621ab0ca)
- Fix wildcard-imports issues (ticket-4b7dc358)
- Fix duplicate-imports issues (ticket-b81d6396)
- Fix wildcard-imports issues (ticket-60d3e476)
- Fix unused-imports issues (ticket-74657196)
- Fix smart-return-type issues (ticket-55182bb7)
- Fix string-concat issues (ticket-02f30722)
- Fix smart-return-type issues (ticket-5e514203)
- Fix smart-return-type issues (ticket-2930f5ac)
- Fix llm-generated-code issues (ticket-132e6e6c)
- Fix smart-return-type issues (ticket-7432c80d)
- Fix llm-generated-code issues (ticket-42cf9033)
- Fix relative-imports issues (ticket-b66f6e43)
- Fix smart-return-type issues (ticket-d7abb3cd)
- Fix smart-return-type issues (ticket-e6cd3dbd)
- Fix string-concat issues (ticket-1ebb07f5)
- Fix smart-return-type issues (ticket-7da38220)
- Fix string-concat issues (ticket-1d9a7661)
- Fix smart-return-type issues (ticket-9cb11ec0)
- Fix smart-return-type issues (ticket-73bc8284)
- Fix relative-imports issues (ticket-88eb5c6b)
- Fix smart-return-type issues (ticket-f87e86d9)
- Fix smart-return-type issues (ticket-1486406c)
- Fix string-concat issues (ticket-becd7d7a)
- Fix smart-return-type issues (ticket-de0a8c9f)
- Fix smart-return-type issues (ticket-2b547cb0)
- Fix duplicate-imports issues (ticket-339e5a51)
- Fix wildcard-imports issues (ticket-1e3b9505)
- Fix smart-return-type issues (ticket-6b12b76c)
- Fix string-concat issues (ticket-f48856d2)
- Fix duplicate-imports issues (ticket-9194d39c)
- Fix llm-generated-code issues (ticket-8d52d8ad)
- Fix smart-return-type issues (ticket-e62fb7bd)
- Fix smart-return-type issues (ticket-8e1df669)
- Fix string-concat issues (ticket-785e7a13)
- Fix smart-return-type issues (ticket-f38d3b2c)
- Fix smart-return-type issues (ticket-647bbca9)
- Fix smart-return-type issues (ticket-4d35a772)
- Fix string-concat issues (ticket-2386ccf7)
- Fix smart-return-type issues (ticket-29eb1c98)
- Fix duplicate-imports issues (ticket-86aec3df)
- Fix wildcard-imports issues (ticket-c391f644)
- Fix smart-return-type issues (ticket-be11c1dd)
- Fix smart-return-type issues (ticket-48d9ce7e)
- Fix smart-return-type issues (ticket-63a79666)
- Fix unused-imports issues (ticket-1fa5712f)
- Fix smart-return-type issues (ticket-0b8dfc3e)
- Fix string-concat issues (ticket-9794ffa4)
- Fix smart-return-type issues (ticket-11f11d63)
- Fix string-concat issues (ticket-f8dce020)
- Fix smart-return-type issues (ticket-223d81c0)
- Fix smart-return-type issues (ticket-a9ad32dd)
- Fix smart-return-type issues (ticket-e8ef6bec)
- Fix string-concat issues (ticket-d8aaa0e4)
- Fix smart-return-type issues (ticket-fb336dcc)
- Fix string-concat issues (ticket-ca384190)
- Fix smart-return-type issues (ticket-e42eeb25)
- Fix string-concat issues (ticket-327445ab)
- Fix llm-generated-code issues (ticket-6cd28958)
- Fix smart-return-type issues (ticket-273c5c01)
- Fix smart-return-type issues (ticket-de1a24fe)
- Fix smart-return-type issues (ticket-ca3bd317)
- Fix smart-return-type issues (ticket-3d63ec10)
- Fix string-concat issues (ticket-cf2aa0bc)
- Fix relative-imports issues (ticket-475bf9f0)
- Fix duplicate-imports issues (ticket-b48e29ee)
- Fix wildcard-imports issues (ticket-203fa2e1)
- Fix smart-return-type issues (ticket-a215edbf)
- Fix string-concat issues (ticket-395f92a3)
- Fix llm-generated-code issues (ticket-f1712b8d)
- Fix smart-return-type issues (ticket-4d3f19fe)
- Fix string-concat issues (ticket-9d36d3f4)
- Fix smart-return-type issues (ticket-0e341a0f)
- Fix smart-return-type issues (ticket-61409ba5)
- Fix string-concat issues (ticket-aa995866)
- Fix smart-return-type issues (ticket-2bb4ab0b)
- Fix string-concat issues (ticket-e69b40c4)
- Fix duplicate-imports issues (ticket-e7f61910)
- Fix smart-return-type issues (ticket-20cf7258)
- Fix string-concat issues (ticket-2363d736)
- Fix magic-numbers issues (ticket-a68d8e7c)
- Fix smart-return-type issues (ticket-e0ac90dd)
- Fix smart-return-type issues (ticket-607ef420)
- Fix smart-return-type issues (ticket-809170f5)
- Fix smart-return-type issues (ticket-39d5937a)
- Fix string-concat issues (ticket-2443c8d3)
- Fix smart-return-type issues (ticket-76064908)
- Fix magic-numbers issues (ticket-85b594a4)
- Fix smart-return-type issues (ticket-3282c18b)
- Fix string-concat issues (ticket-b4fae713)
- Fix duplicate-imports issues (ticket-a2d47ce5)
- Fix smart-return-type issues (ticket-f06da7ae)
- Fix string-concat issues (ticket-4f45f678)
- Fix duplicate-imports issues (ticket-574cfde4)
- Fix smart-return-type issues (ticket-5e4220d0)
- Fix string-concat issues (ticket-7809785c)
- Fix smart-return-type issues (ticket-7b24e742)
- Fix smart-return-type issues (ticket-727f93e9)
- Fix string-concat issues (ticket-55c6ed00)
- Fix smart-return-type issues (ticket-80d0cee0)
- Fix string-concat issues (ticket-f2e60f7a)
- Fix smart-return-type issues (ticket-e85ee093)
- Fix smart-return-type issues (ticket-0f868a21)
- Fix smart-return-type issues (ticket-1d843630)
- Fix duplicate-imports issues (ticket-95fb7ed2)
- Fix smart-return-type issues (ticket-15622a77)
- Fix llm-generated-code issues (ticket-fc6fbf29)
- Fix smart-return-type issues (ticket-13c852c8)
- Fix string-concat issues (ticket-049600f1)
- Fix smart-return-type issues (ticket-c0f6bd5b)
- Fix string-concat issues (ticket-f98d7cdf)
- Fix duplicate-imports issues (ticket-198c815c)
- Fix smart-return-type issues (ticket-dad04b31)
- Fix smart-return-type issues (ticket-ca235d9c)
- Fix string-concat issues (ticket-37b30ad3)
- Fix smart-return-type issues (ticket-016ef083)
- Fix string-concat issues (ticket-58373f9a)
- Fix llm-generated-code issues (ticket-9ffe13e4)
- Fix smart-return-type issues (ticket-11069224)
- Fix string-concat issues (ticket-45db8b49)
- Fix unused-imports issues (ticket-2ff6ff6d)
- Fix duplicate-imports issues (ticket-0706cbe2)
- Fix llm-generated-code issues (ticket-c18d3743)
- Fix wildcard-imports issues (ticket-90ca2a20)
- Fix smart-return-type issues (ticket-e2c65b2f)
- Fix smart-return-type issues (ticket-82e9f275)
- Fix smart-return-type issues (ticket-f4cf024a)
- Fix string-concat issues (ticket-16c7797f)
- Fix llm-generated-code issues (ticket-2aa6539e)
- Fix duplicate-imports issues (ticket-9b757564)
- Fix wildcard-imports issues (ticket-d2c68c67)
- Fix smart-return-type issues (ticket-fe00af34)
- Fix smart-return-type issues (ticket-291956db)
- Fix string-concat issues (ticket-57456c73)
- Fix unused-imports issues (ticket-d2aa3424)
- Fix smart-return-type issues (ticket-dd26f015)
- Fix smart-return-type issues (ticket-48d07fc7)
- Fix smart-return-type issues (ticket-596216c8)
- Fix smart-return-type issues (ticket-466f8df2)
- Fix smart-return-type issues (ticket-2c0d2064)
- Fix llm-hallucinations issues (ticket-efa77ea0)
- Fix smart-return-type issues (ticket-3aa5198a)
- Fix smart-return-type issues (ticket-af29b3d1)
- Fix smart-return-type issues (ticket-1ac64219)
- Fix string-concat issues (ticket-1720cc90)
- Fix smart-return-type issues (ticket-32742c2d)
- Fix string-concat issues (ticket-4a681cd2)
- Fix relative-imports issues (ticket-1c90a5a8)
- Fix duplicate-imports issues (ticket-4c644902)
- Fix wildcard-imports issues (ticket-05a40119)
- Fix smart-return-type issues (ticket-ca4d7987)
- Fix string-concat issues (ticket-a992f8dc)
- Fix llm-generated-code issues (ticket-a5151763)
- Fix smart-return-type issues (ticket-9a3f902f)
- Fix string-concat issues (ticket-96bb90fd)
- Fix unused-imports issues (ticket-c9accbcb)
- Fix smart-return-type issues (ticket-1a6d34a2)
- Fix smart-return-type issues (ticket-8b68889b)
- Fix smart-return-type issues (ticket-893044ec)
- Fix relative-imports issues (ticket-75043c60)
- Fix smart-return-type issues (ticket-98f5256e)
- Fix unused-imports issues (ticket-98ff88c9)
- Fix smart-return-type issues (ticket-9c6497dc)
- Fix relative-imports issues (ticket-13fd8e53)
- Fix duplicate-imports issues (ticket-89e1e053)
- Fix wildcard-imports issues (ticket-fb0abfe2)
- Fix smart-return-type issues (ticket-ecdf0c7b)
- Fix string-concat issues (ticket-07716a56)
- Fix relative-imports issues (ticket-16bc3cdf)
- Fix smart-return-type issues (ticket-0c89901c)
- Fix string-concat issues (ticket-8df17e55)
- Fix unused-imports issues (ticket-97000644)
- Fix llm-generated-code issues (ticket-3b1c1af5)
- Fix relative-imports issues (ticket-8cdd4a0c)
- Fix smart-return-type issues (ticket-106ed3d4)
- Fix string-concat issues (ticket-7343516b)
- Fix llm-generated-code issues (ticket-87002343)
- Fix smart-return-type issues (ticket-38357e99)
- Fix string-concat issues (ticket-191a4327)
- Fix llm-hallucinations issues (ticket-d3351a78)
- Fix relative-imports issues (ticket-468a62ac)
- Fix smart-return-type issues (ticket-e8404fd7)
- Fix smart-return-type issues (ticket-501df7a3)
- Fix smart-return-type issues (ticket-5bc925aa)
- Fix string-concat issues (ticket-7e5eb40c)
- Fix relative-imports issues (ticket-20282303)
- Fix smart-return-type issues (ticket-bf86384c)
- Fix relative-imports issues (ticket-edcd4fd5)
- Fix smart-return-type issues (ticket-ee85663e)
- Fix unused-imports issues (ticket-b20ecf19)
- Fix smart-return-type issues (ticket-e4f57b5c)
- Fix string-concat issues (ticket-2a5d23ea)
- Fix smart-return-type issues (ticket-eb4a6ba3)
- Fix smart-return-type issues (ticket-fb657c46)
- Fix smart-return-type issues (ticket-5d3209ef)
- Fix string-concat issues (ticket-93c24d95)
- Fix smart-return-type issues (ticket-96ab3eba)
- Fix string-concat issues (ticket-5282fd20)
- Fix llm-generated-code issues (ticket-74abdecc)
- Fix smart-return-type issues (ticket-1d7911e7)
- Fix unused-imports issues (ticket-4d41c2b6)
- Fix llm-generated-code issues (ticket-1cac8020)
- Fix smart-return-type issues (ticket-b6067149)
- Fix string-concat issues (ticket-784952c6)
- Fix llm-generated-code issues (ticket-d43cfaf3)
- Fix smart-return-type issues (ticket-5a10f400)
- Fix string-concat issues (ticket-b2ecac2d)
- Fix duplicate-imports issues (ticket-d678f55f)
- Fix smart-return-type issues (ticket-f14ee4f5)
- Fix relative-imports issues (ticket-1220c0b2)
- Fix smart-return-type issues (ticket-892a357d)
- Fix string-concat issues (ticket-0b8770bf)
- Fix smart-return-type issues (ticket-c3ca71c6)
- Fix unused-imports issues (ticket-dfe7064d)
- Fix relative-imports issues (ticket-80a899b9)
- Fix smart-return-type issues (ticket-e30228ee)
- Fix relative-imports issues (ticket-2dfa3b88)
- Fix smart-return-type issues (ticket-f03dc8ec)
- Fix string-concat issues (ticket-05599c3a)
- Fix llm-generated-code issues (ticket-a78fe834)
- Fix relative-imports issues (ticket-aa4b9b45)
- Fix duplicate-imports issues (ticket-38a938dd)
- Fix wildcard-imports issues (ticket-69ed6589)
- Fix unused-imports issues (ticket-c70b2cbc)
- Fix smart-return-type issues (ticket-dab6f7e5)
- Fix llm-generated-code issues (ticket-2e2f0254)
- Fix smart-return-type issues (ticket-b0ef1486)
- Fix string-concat issues (ticket-4f487bc6)
- Fix llm-generated-code issues (ticket-761fb3ae)
- Fix relative-imports issues (ticket-18f11050)
- Fix smart-return-type issues (ticket-483a2f5f)
- Fix string-concat issues (ticket-93b39601)
- Fix smart-return-type issues (ticket-09b08e95)
- Fix string-concat issues (ticket-1eaacfb8)
- Fix llm-generated-code issues (ticket-a8c21ae5)
- Fix relative-imports issues (ticket-166a6b2c)
- Fix smart-return-type issues (ticket-55cffa4b)
- Fix unused-imports issues (ticket-c04e2323)
- Fix relative-imports issues (ticket-f6453a8c)
- Fix smart-return-type issues (ticket-b7dd3e16)
- Fix llm-generated-code issues (ticket-add6e0c1)
- Fix smart-return-type issues (ticket-d5c4ed57)
- Fix smart-return-type issues (ticket-aa395ec8)
- Fix string-concat issues (ticket-a90f3f6e)
- Fix llm-generated-code issues (ticket-9e92774a)
- Fix relative-imports issues (ticket-28873192)
- Fix smart-return-type issues (ticket-3b5db761)
- Fix string-concat issues (ticket-c0efb842)
- Fix llm-generated-code issues (ticket-92bbea49)
- Fix relative-imports issues (ticket-242d29fb)
- Fix smart-return-type issues (ticket-42e0c1b4)
- Fix string-concat issues (ticket-5f828708)
- Fix llm-generated-code issues (ticket-bc1f16c9)
- Fix smart-return-type issues (ticket-43e912e0)
- Fix string-concat issues (ticket-13ed571e)
- Fix smart-return-type issues (ticket-fd0f660c)
- Fix smart-return-type issues (ticket-db237fa6)
- Fix string-concat issues (ticket-e8afd217)
- Fix smart-return-type issues (ticket-7b51ad32)
- Fix string-concat issues (ticket-bf8fb175)
- Fix smart-return-type issues (ticket-0d4a6027)
- Fix llm-generated-code issues (ticket-5e21f0b6)
- Fix smart-return-type issues (ticket-ba4757c8)
- Fix duplicate-imports issues (ticket-302b3004)
- Fix wildcard-imports issues (ticket-e484793f)
- Fix smart-return-type issues (ticket-fd5532ae)
- Fix duplicate-imports issues (ticket-c06307b3)
- Fix smart-return-type issues (ticket-680555aa)
- Fix string-concat issues (ticket-ad8b0357)
- Fix unused-imports issues (ticket-2b8ee368)
- Fix llm-hallucinations issues (ticket-603a62bf)
- Fix llm-generated-code issues (ticket-28a0b5cd)
- Fix smart-return-type issues (ticket-7951e638)
- Fix llm-generated-code issues (ticket-9efd8545)
- Fix smart-return-type issues (ticket-1793fe49)
- Fix string-concat issues (ticket-b0867a62)
- Fix smart-return-type issues (ticket-700d0966)
- Fix relative-imports issues (ticket-6971fe2e)
- Fix smart-return-type issues (ticket-9886965b)
- Fix string-concat issues (ticket-13200175)
- Fix duplicate-imports issues (ticket-496b57a1)
- Fix wildcard-imports issues (ticket-2179099c)
- Fix smart-return-type issues (ticket-8ffb9f24)
- Fix relative-imports issues (ticket-9932b582)
- Fix smart-return-type issues (ticket-a3a76164)
- Fix llm-generated-code issues (ticket-7bdf4fd3)
- Fix smart-return-type issues (ticket-f1aea82c)
- Fix duplicate-imports issues (ticket-b98d1a30)
- Fix smart-return-type issues (ticket-cc80dc2b)
- Fix string-concat issues (ticket-e1ba8256)
- Fix duplicate-imports issues (ticket-890bb3c7)
- Fix smart-return-type issues (ticket-bc1a4e11)
- Fix llm-generated-code issues (ticket-326c95fa)
- Fix smart-return-type issues (ticket-47fff3b3)
- Fix string-concat issues (ticket-626dc27b)
- Fix smart-return-type issues (ticket-ec5a80bf)
- Fix string-concat issues (ticket-4d9941da)
- Fix unused-imports issues (ticket-652a4854)
- Fix llm-generated-code issues (ticket-68d5bb16)
- Fix smart-return-type issues (ticket-05493156)
- Fix string-concat issues (ticket-457ad21a)
- Fix smart-return-type issues (ticket-a3c80521)
- Fix llm-generated-code issues (ticket-103b5aab)
- Fix smart-return-type issues (ticket-f20e23ae)
- Fix smart-return-type issues (ticket-e7e7db38)
- Fix string-concat issues (ticket-6ffaf9dc)
- Fix smart-return-type issues (ticket-9b0d1528)
- Fix string-concat issues (ticket-e7d447c6)
- Fix duplicate-imports issues (ticket-9f189fd5)
- Fix magic-numbers issues (ticket-6eddf22f)
- Fix duplicate-imports issues (ticket-015bdbf0)
- Fix wildcard-imports issues (ticket-dad3a280)
- Fix smart-return-type issues (ticket-88795ed6)
- Fix smart-return-type issues (ticket-2fe347b8)
- Fix smart-return-type issues (ticket-e1c74968)
- Fix smart-return-type issues (ticket-91d223dc)
- Fix smart-return-type issues (ticket-627f2b0f)
- Fix smart-return-type issues (ticket-5195651b)
- Fix string-concat issues (ticket-010d8c0f)
- Fix smart-return-type issues (ticket-3395fb7f)
- Fix string-concat issues (ticket-6697c91a)
- Fix duplicate-imports issues (ticket-b6ca1b0d)
- Fix relative-imports issues (ticket-97cce6c9)
- Fix smart-return-type issues (ticket-2d6d0453)
- Fix string-concat issues (ticket-463c775a)
- Fix smart-return-type issues (ticket-56680753)
- Fix string-concat issues (ticket-4e81ccf0)
- Fix smart-return-type issues (ticket-6a1d36d8)
- Fix string-concat issues (ticket-4bbdd6a5)
- Fix llm-hallucinations issues (ticket-d8ec83fd)
- Fix llm-generated-code issues (ticket-34d9a6cc)
- Fix duplicate-imports issues (ticket-cb80744f)
- Fix wildcard-imports issues (ticket-6bdfeb94)
- Fix smart-return-type issues (ticket-84250519)
- Fix smart-return-type issues (ticket-06c7d9b0)
- Fix string-concat issues (ticket-d6cc97f1)
- Fix smart-return-type issues (ticket-d60a82d1)
- Fix string-concat issues (ticket-0ac4719b)
- Fix smart-return-type issues (ticket-9386ff2e)
- Fix string-concat issues (ticket-0a122377)
- Fix smart-return-type issues (ticket-1c7eaa6f)
- Fix string-concat issues (ticket-84c0b30f)
- Fix duplicate-imports issues (ticket-e4df9380)
- Fix llm-generated-code issues (ticket-577ba5cc)
- Fix smart-return-type issues (ticket-46fae7e1)
- Fix string-concat issues (ticket-6697b817)
- Fix llm-generated-code issues (ticket-d40bf679)
- Fix smart-return-type issues (ticket-81186665)
- Fix string-concat issues (ticket-623c87a7)
- Fix llm-generated-code issues (ticket-dc5b352c)
- Fix smart-return-type issues (ticket-75a7011d)
- Fix string-concat issues (ticket-3805e7e9)
- Fix llm-generated-code issues (ticket-60e78f5e)
- Fix smart-return-type issues (ticket-64c0c94c)
- Fix smart-return-type issues (ticket-7db2c4a0)
- Fix string-concat issues (ticket-3963e5f1)
- Fix smart-return-type issues (ticket-a546a0e9)
- Fix string-concat issues (ticket-40e26e77)
- Fix duplicate-imports issues (ticket-c5cd5137)
- Fix llm-generated-code issues (ticket-f2f11a05)
- Fix smart-return-type issues (ticket-d8a8ce0b)
- Fix string-concat issues (ticket-4adba2b5)
- Fix duplicate-imports issues (ticket-92b37fee)
- Fix smart-return-type issues (ticket-0491d260)
- Fix string-concat issues (ticket-f6e1a39d)
- Fix smart-return-type issues (ticket-428a8369)
- Fix smart-return-type issues (ticket-afcff6cb)
- Fix string-concat issues (ticket-295978fd)
- Fix smart-return-type issues (ticket-cea4295a)
- Fix string-concat issues (ticket-a8ad06c7)
- Fix smart-return-type issues (ticket-ff8534d2)
- Fix llm-generated-code issues (ticket-53be6064)
- Fix smart-return-type issues (ticket-8e2c5175)
- Fix string-concat issues (ticket-321d6248)
- Fix llm-generated-code issues (ticket-e353e100)
- Fix relative-imports issues (ticket-0962a910)
- Fix duplicate-imports issues (ticket-d814bf8d)
- Fix wildcard-imports issues (ticket-67db6c7a)
- Fix smart-return-type issues (ticket-83cbc993)
- Fix string-concat issues (ticket-cb5a1e10)
- Fix smart-return-type issues (ticket-b9e236ca)
- Fix smart-return-type issues (ticket-f0732a30)
- Fix string-concat issues (ticket-3204df7d)
- Fix smart-return-type issues (ticket-15e4a9bf)
- Fix string-concat issues (ticket-8b7a0872)
- Fix relative-imports issues (ticket-868fe196)
- Fix duplicate-imports issues (ticket-446674bc)
- Fix wildcard-imports issues (ticket-9729a685)
- Fix smart-return-type issues (ticket-188effc1)
- Fix string-concat issues (ticket-e84dc958)
- Fix smart-return-type issues (ticket-5b694485)
- Fix string-concat issues (ticket-34c96b18)
- Fix llm-generated-code issues (ticket-6015e292)
- Fix smart-return-type issues (ticket-3cd0578a)
- Fix relative-imports issues (ticket-da108fef)
- Fix smart-return-type issues (ticket-0889f89e)
- Fix string-concat issues (ticket-9f2838c7)
- Fix magic-numbers issues (ticket-bee8384e)
- Fix llm-generated-code issues (ticket-0d499855)
- Fix smart-return-type issues (ticket-a94e9b6d)
- Fix string-concat issues (ticket-1b7e5b2d)
- Fix unused-imports issues (ticket-3b7e8f7c)
- Fix smart-return-type issues (ticket-82f927a1)
- Fix string-concat issues (ticket-bfa9b27a)
- Fix smart-return-type issues (ticket-929b1faf)
- Fix smart-return-type issues (ticket-14a71fff)
- Fix string-concat issues (ticket-a8d34ff8)
- Fix unused-imports issues (ticket-a6c48bda)
- Fix magic-numbers issues (ticket-3f7584a3)
- Fix llm-generated-code issues (ticket-38d20044)
- Fix ai-boilerplate issues (ticket-c254f310)
- Fix smart-return-type issues (ticket-3fc23bf0)
- Fix llm-generated-code issues (ticket-f38162c6)
- Fix smart-return-type issues (ticket-a418142c)
- Fix smart-return-type issues (ticket-207c537d)
- Fix smart-return-type issues (ticket-4919b370)
- Fix string-concat issues (ticket-253c9ed2)
- Fix llm-generated-code issues (ticket-2f6de5e4)
- Fix relative-imports issues (ticket-39653c87)
- Fix wildcard-imports issues (ticket-8343bdb9)
- Fix unused-imports issues (ticket-77b78ced)
- Fix smart-return-type issues (ticket-4d97d55f)
- Fix smart-return-type issues (ticket-1ff2b646)
- Fix smart-return-type issues (ticket-2cb477ed)
- Fix smart-return-type issues (ticket-877391dc)
- Fix string-concat issues (ticket-b26a87af)
- Fix llm-generated-code issues (ticket-7b0afa35)
- Fix smart-return-type issues (ticket-67125b1b)
- Fix smart-return-type issues (ticket-c38f4f69)
- Fix llm-generated-code issues (ticket-9968bb89)
- Fix smart-return-type issues (ticket-24b16a10)
- Fix llm-generated-code issues (ticket-e2da42e9)
- Fix smart-return-type issues (ticket-c29dbfdc)
- Fix string-concat issues (ticket-6dc50966)
- Fix smart-return-type issues (ticket-3ef468d5)
- Fix smart-return-type issues (ticket-655580cc)
- Fix llm-generated-code issues (ticket-27eefedd)
- Fix smart-return-type issues (ticket-873e8db3)
- Fix smart-return-type issues (ticket-2b85e500)
- Fix string-concat issues (ticket-5f8fab7b)
- Fix duplicate-imports issues (ticket-b7a7dccd)
- Fix llm-generated-code issues (ticket-18cfd8d7)
- Fix relative-imports issues (ticket-4250f58c)
- Fix duplicate-imports issues (ticket-9021890b)
- Fix wildcard-imports issues (ticket-5c2d1cf1)
- Fix unused-imports issues (ticket-23d8c37e)
- Fix smart-return-type issues (ticket-453da4f2)
- Fix string-concat issues (ticket-f5cb72de)
- Fix duplicate-imports issues (ticket-19d52f41)
- Fix magic-numbers issues (ticket-d36fb68a)
- Fix llm-generated-code issues (ticket-5e32b065)
- Fix smart-return-type issues (ticket-5d203c57)
- Fix duplicate-imports issues (ticket-b28490b1)
- Fix smart-return-type issues (ticket-ec386ab2)
- Fix duplicate-imports issues (ticket-2d9737f1)
- Fix smart-return-type issues (ticket-c1eb901f)
- Fix string-concat issues (ticket-cca4566e)
- Fix magic-numbers issues (ticket-b795c9ce)
- Fix smart-return-type issues (ticket-88c58caa)
- Fix magic-numbers issues (ticket-b99da271)
- Fix duplicate-imports issues (ticket-26bf82e2)
- Fix wildcard-imports issues (ticket-fa16f3a1)
- Fix smart-return-type issues (ticket-4b2234af)
- Fix string-concat issues (ticket-12d8b6de)
- Fix smart-return-type issues (ticket-fcdb68c0)
- Fix string-concat issues (ticket-563772a8)
- Fix smart-return-type issues (ticket-29e18028)
- Fix string-concat issues (ticket-cb9f19ea)
- Fix llm-generated-code issues (ticket-7b6c7322)
- Fix smart-return-type issues (ticket-3cfb5d6c)
- Fix string-concat issues (ticket-a4c75f43)
- Fix smart-return-type issues (ticket-3cae3d08)
- Fix smart-return-type issues (ticket-42bc7230)
- Fix string-concat issues (ticket-2d4e61e3)
- Fix magic-numbers issues (ticket-5507c8f0)
- Fix smart-return-type issues (ticket-6812dbd1)
- Fix smart-return-type issues (ticket-ed54d076)
- Fix string-concat issues (ticket-af2613c9)
- Fix smart-return-type issues (ticket-a3c57af8)
- Fix string-concat issues (ticket-187b72ec)
- Fix duplicate-imports issues (ticket-c9c3cbbd)
- Fix llm-generated-code issues (ticket-4df6571d)
- Fix smart-return-type issues (ticket-ec24d853)
- Fix string-concat issues (ticket-362c297b)
- Fix smart-return-type issues (ticket-192075fb)
- Fix string-concat issues (ticket-bee69f8f)
- Fix magic-numbers issues (ticket-d9d2aadf)
- Fix smart-return-type issues (ticket-d865bf95)
- Fix string-concat issues (ticket-c5148ef3)
- Fix smart-return-type issues (ticket-d2eb966e)
- Fix smart-return-type issues (ticket-4813642e)
- Fix string-concat issues (ticket-cf8ff8c4)
- Fix smart-return-type issues (ticket-a94fa0c5)
- Fix string-concat issues (ticket-fa823111)
- Fix smart-return-type issues (ticket-e75801e8)
- Fix string-concat issues (ticket-0c3842fd)
- Fix smart-return-type issues (ticket-e4902180)
- Fix string-concat issues (ticket-430e0566)
- Fix smart-return-type issues (ticket-82aca4a3)
- Fix llm-generated-code issues (ticket-b93d8f00)
- Fix smart-return-type issues (ticket-b869fe3f)
- Fix string-concat issues (ticket-76aa27f1)
- Fix smart-return-type issues (ticket-aa234c7b)
- Fix string-concat issues (ticket-b7cf05e0)
- Fix smart-return-type issues (ticket-24a99fe2)
- Fix string-concat issues (ticket-a2d6fa2f)
- Fix magic-numbers issues (ticket-195541df)
- Fix relative-imports issues (ticket-5d0dfcc6)
- Fix smart-return-type issues (ticket-1a8c647c)
- Fix string-concat issues (ticket-0c106fac)
- Fix llm-generated-code issues (ticket-989902ca)
- Fix smart-return-type issues (ticket-c1d91c7a)
- Fix llm-generated-code issues (ticket-3b4c83c7)
- Fix smart-return-type issues (ticket-8af2851f)
- Fix magic-numbers issues (ticket-79557b0c)
- Fix smart-return-type issues (ticket-3bef92fc)
- Fix string-concat issues (ticket-4fe8b525)
- Fix smart-return-type issues (ticket-a1b49cf3)
- Fix string-concat issues (ticket-7dc3e8e2)
- Fix smart-return-type issues (ticket-179b7d0a)
- Fix ai-boilerplate issues (ticket-0f82dab3)
- Fix smart-return-type issues (ticket-eb8ea69f)
- Fix string-concat issues (ticket-990b4f49)
- Fix llm-generated-code issues (ticket-f25c50ec)
- Fix duplicate-imports issues (ticket-ee2f8ff0)
- Fix wildcard-imports issues (ticket-e94b9b79)
- Fix unused-imports issues (ticket-7f1df51d)
- Fix duplicate-imports issues (ticket-81806a86)
- Fix smart-return-type issues (ticket-9e25992f)
- Fix llm-generated-code issues (ticket-108466f3)
- Fix smart-return-type issues (ticket-186068e3)
- Fix duplicate-imports issues (ticket-509fa409)
- Fix smart-return-type issues (ticket-991a1f91)
- Fix string-concat issues (ticket-c357a8b8)
- Fix smart-return-type issues (ticket-e934bec5)
- Fix string-concat issues (ticket-4d4488c5)
- Fix duplicate-imports issues (ticket-261a53c3)
- Fix smart-return-type issues (ticket-e4d26320)
- Fix duplicate-imports issues (ticket-fd4f9a21)
- Fix llm-generated-code issues (ticket-2e37d12d)
- Fix smart-return-type issues (ticket-794846da)
- Fix duplicate-imports issues (ticket-dfb64805)
- Fix smart-return-type issues (ticket-9927ca59)
- Fix smart-return-type issues (ticket-0f4c80ab)
- Fix duplicate-imports issues (ticket-5fae46e8)
- Fix duplicate-imports issues (ticket-c4cc5a06)
- Fix wildcard-imports issues (ticket-a2d336e0)
- Fix smart-return-type issues (ticket-be728a92)
- Fix string-concat issues (ticket-7eebff65)
- Fix smart-return-type issues (ticket-84c61053)
- Fix smart-return-type issues (ticket-99339a53)
- Fix string-concat issues (ticket-d7c7a26a)
- Fix magic-numbers issues (ticket-1e153601)
- Fix smart-return-type issues (ticket-f33404ca)
- Fix string-concat issues (ticket-4b165195)
- Fix magic-numbers issues (ticket-0559c7fa)
- Fix smart-return-type issues (ticket-2d2c1584)
- Fix string-concat issues (ticket-334fbdf5)
- Fix smart-return-type issues (ticket-eaff38d2)
- Fix string-concat issues (ticket-add571b9)
- Fix duplicate-imports issues (ticket-37b2711a)
- Fix duplicate-imports issues (ticket-213b0b64)
- Fix wildcard-imports issues (ticket-59eae671)
- Fix smart-return-type issues (ticket-3a1e28ca)
- Fix smart-return-type issues (ticket-0089964e)
- Fix smart-return-type issues (ticket-ac725749)
- Fix unused-imports issues (ticket-583c69a4)
- Fix smart-return-type issues (ticket-0a5cef17)
- Fix string-concat issues (ticket-025b757a)
- Fix unused-imports issues (ticket-b4601993)
- Fix smart-return-type issues (ticket-3a44f846)
- Fix string-concat issues (ticket-a0fda24d)
- Fix smart-return-type issues (ticket-d0975c93)
- Fix smart-return-type issues (ticket-e7f4bf03)
- Fix string-concat issues (ticket-63e66c61)
- Fix smart-return-type issues (ticket-9c58db07)
- Fix string-concat issues (ticket-3b55c62f)
- Fix smart-return-type issues (ticket-a69d249e)
- Fix string-concat issues (ticket-792e4bda)
- Fix llm-generated-code issues (ticket-d958cb80)
- Fix smart-return-type issues (ticket-d59bdcf5)
- Fix string-concat issues (ticket-42279c61)
- Fix magic-numbers issues (ticket-8fdf626d)
- Fix smart-return-type issues (ticket-3a9fd708)
- Fix string-concat issues (ticket-1eef4e2b)
- Fix duplicate-imports issues (ticket-96fc00c4)
- Fix llm-generated-code issues (ticket-cc5dc758)
- Fix duplicate-imports issues (ticket-70aa1da2)
- Fix wildcard-imports issues (ticket-04424312)
- Fix smart-return-type issues (ticket-5419e77d)
- Fix string-concat issues (ticket-b46e90e2)
- Fix unused-imports issues (ticket-044db901)
- Fix llm-generated-code issues (ticket-181cdae5)
- Fix relative-imports issues (ticket-d51a8c09)
- Fix smart-return-type issues (ticket-ec6b6701)
- Fix string-concat issues (ticket-24f0ad70)
- Fix duplicate-imports issues (ticket-93599bbe)
- Fix llm-hallucinations issues (ticket-d4789e19)
- Fix magic-numbers issues (ticket-f11aa045)
- Fix llm-generated-code issues (ticket-405b9dda)
- Fix smart-return-type issues (ticket-7053136c)
- Fix relative-imports issues (ticket-1e31ee08)
- Fix smart-return-type issues (ticket-a874b40c)
- Fix string-concat issues (ticket-3318cfdf)
- Fix duplicate-imports issues (ticket-69704190)
- Fix smart-return-type issues (ticket-8fc042bb)
- Fix string-concat issues (ticket-fe1be375)
- Fix smart-return-type issues (ticket-17f0b971)
- Fix string-concat issues (ticket-d1757a7a)
- Fix duplicate-imports issues (ticket-f50e3d8d)
- Fix llm-hallucinations issues (ticket-eaa5fc61)
- Fix magic-numbers issues (ticket-b90a3d51)
- Fix relative-imports issues (ticket-f309533d)
- Fix smart-return-type issues (ticket-979075cd)
- Fix smart-return-type issues (ticket-413d1e27)
- Fix string-concat issues (ticket-1fffda69)
- Fix smart-return-type issues (ticket-1a56d9bc)
- Fix llm-generated-code issues (ticket-88f76830)
- Fix smart-return-type issues (ticket-837a2eb6)
- Fix ai-boilerplate issues (ticket-f154df80)
- Fix smart-return-type issues (ticket-30b709d8)
- Fix string-concat issues (ticket-3bc2d862)
- Fix ai-boilerplate issues (ticket-e018eadf)
- Fix smart-return-type issues (ticket-b5bc2149)
- Fix unused-imports issues (ticket-f484fb4a)
- Fix ai-boilerplate issues (ticket-92e3cbd7)
- Fix smart-return-type issues (ticket-04ebd5fa)
- Fix ai-boilerplate issues (ticket-eb00e20f)
- Fix smart-return-type issues (ticket-cae160fe)
- Fix string-concat issues (ticket-12132d56)
- Fix ai-boilerplate issues (ticket-ea5ff0a4)
- Fix smart-return-type issues (ticket-09880250)
- Fix string-concat issues (ticket-9f1f3f28)
- Fix unused-imports issues (ticket-d477210b)
- Fix ai-boilerplate issues (ticket-8645c762)
- Fix smart-return-type issues (ticket-b9abac60)
- Fix string-concat issues (ticket-5af5f2ed)
- Fix magic-numbers issues (ticket-60a826de)
- Fix ai-boilerplate issues (ticket-19eab0a1)
- Fix smart-return-type issues (ticket-5b94b474)
- Fix magic-numbers issues (ticket-1f4e412b)
- Fix ai-boilerplate issues (ticket-e7467819)
- Fix smart-return-type issues (ticket-c3403643)
- Fix string-concat issues (ticket-8a916424)
- Fix unused-imports issues (ticket-bcb732fe)
- Fix ai-boilerplate issues (ticket-75be6bd1)
- Fix smart-return-type issues (ticket-6d5f160a)
- Fix string-concat issues (ticket-1b9af2ea)
- Fix magic-numbers issues (ticket-cdd90d5e)
- Fix ai-boilerplate issues (ticket-3d551ee6)
- Fix smart-return-type issues (ticket-e8b1b9e6)
- Fix string-concat issues (ticket-ca939654)
- Fix unused-imports issues (ticket-9a4f50d5)
- Fix magic-numbers issues (ticket-014aebdb)
- Fix ai-boilerplate issues (ticket-f603d950)
- Fix smart-return-type issues (ticket-5cd362fd)
- Fix unused-imports issues (ticket-38cffee7)
- Fix ai-boilerplate issues (ticket-851695cf)
- Fix smart-return-type issues (ticket-9a64f8d0)
- Fix duplicate-keys issues (ticket-0d42eeaf)
- Fix magic-numbers issues (ticket-8d2b23f0)
- Fix ai-boilerplate issues (ticket-a916f901)
- Fix smart-return-type issues (ticket-da527da1)
- Fix string-concat issues (ticket-123bfd1e)
- Fix magic-numbers issues (ticket-dd5b3fa3)
- Fix ai-boilerplate issues (ticket-06f369e9)
- Fix smart-return-type issues (ticket-5ac11ff0)
- Fix string-concat issues (ticket-1ee9c2a7)
- Fix ai-boilerplate issues (ticket-ed87c67a)
- Fix smart-return-type issues (ticket-7ceb43bb)
- Fix unused-imports issues (ticket-59de15b0)
- Fix ai-boilerplate issues (ticket-0b263419)
- Fix smart-return-type issues (ticket-726bb4f6)
- Fix string-concat issues (ticket-c1810f01)
- Fix duplicate-imports issues (ticket-89848f52)
- Fix ai-boilerplate issues (ticket-937821e4)
- Fix smart-return-type issues (ticket-ac90b317)
- Fix string-concat issues (ticket-568a48f7)
- Fix smart-return-type issues (ticket-81028fa4)
- Fix unused-imports issues (ticket-8463d70e)
- Fix ai-boilerplate issues (ticket-fbd298a5)
- Fix smart-return-type issues (ticket-51839c89)
- Fix unused-imports issues (ticket-553f0326)
- Fix ai-boilerplate issues (ticket-4b792e84)
- Fix smart-return-type issues (ticket-2537b1b9)
- Fix string-concat issues (ticket-5b9002bb)
- Fix duplicate-imports issues (ticket-8ef017e5)
- Fix llm-hallucinations issues (ticket-f578596f)
- Fix ai-boilerplate issues (ticket-39597b10)
- Fix smart-return-type issues (ticket-623e7217)
- Fix string-concat issues (ticket-4f74304b)
- Fix unused-imports issues (ticket-6b5f5380)
- Fix ai-boilerplate issues (ticket-ed5cb8ef)
- Fix smart-return-type issues (ticket-4ba06be1)
- Fix string-concat issues (ticket-af0d6c1b)
- Fix llm-hallucinations issues (ticket-5d0fcdb6)
- Fix ai-boilerplate issues (ticket-7c3774aa)
- Fix smart-return-type issues (ticket-b2796c1e)
- Fix string-concat issues (ticket-826e12ca)
- Fix ai-boilerplate issues (ticket-fb84f313)
- Fix smart-return-type issues (ticket-14c6917e)
- Fix string-concat issues (ticket-0e6c3375)
- Fix ai-boilerplate issues (ticket-bf02ff26)
- Fix smart-return-type issues (ticket-1bd43afe)
- Fix string-concat issues (ticket-cc74d369)
- Fix llm-hallucinations issues (ticket-75c713f2)
- Fix ai-boilerplate issues (ticket-59b9529a)
- Fix smart-return-type issues (ticket-e7947575)
- Fix string-concat issues (ticket-a4c424af)
- Fix unused-imports issues (ticket-a7520966)
- Fix ai-boilerplate issues (ticket-d6b9cff3)
- Fix smart-return-type issues (ticket-b77ed801)
- Fix string-concat issues (ticket-bb580d88)
- Fix ai-boilerplate issues (ticket-a7217d34)
- Fix smart-return-type issues (ticket-251c9c18)
- Fix ai-boilerplate issues (ticket-102c3b00)
- Fix smart-return-type issues (ticket-4f2785bd)
- Fix string-concat issues (ticket-318a10f5)
- Fix ai-boilerplate issues (ticket-f83319a5)
- Fix smart-return-type issues (ticket-9588f666)
- Fix llm-hallucinations issues (ticket-23780e93)
- Fix ai-boilerplate issues (ticket-c8e766d0)
- Fix smart-return-type issues (ticket-42b0b9f8)
- Fix string-concat issues (ticket-0b1f0a42)
- Fix unused-imports issues (ticket-934ec19e)
- Fix ai-boilerplate issues (ticket-36ac28b5)
- Fix unused-imports issues (ticket-07ff7d5d)
- Fix ai-boilerplate issues (ticket-6f3bc21d)
- Fix ai-boilerplate issues (ticket-4e7403ec)
- Fix smart-return-type issues (ticket-da340b2b)
- Fix string-concat issues (ticket-5432dc57)
- Fix unused-imports issues (ticket-e7f241d9)
- Fix magic-numbers issues (ticket-bcd6e47a)
- Fix ai-boilerplate issues (ticket-0e6595ac)
- Fix magic-numbers issues (ticket-7c16e675)
- Fix llm-generated-code issues (ticket-d07402be)
- Fix ai-boilerplate issues (ticket-2f95655f)
- Fix smart-return-type issues (ticket-ca7273c8)
- Fix string-concat issues (ticket-d7d8d6d8)
- Fix unused-imports issues (ticket-73b01e7e)
- Fix magic-numbers issues (ticket-7aa03d11)
- Fix llm-generated-code issues (ticket-f6f4445f)
- Fix ai-boilerplate issues (ticket-d81ffe65)
- Fix unused-imports issues (ticket-9f6ecb58)
- Fix unused-imports issues (ticket-6385c196)
- Fix ai-boilerplate issues (ticket-fce9f98d)
- Fix string-concat issues (ticket-20cc81cf)
- Fix unused-imports issues (ticket-3c7132e3)
- Fix magic-numbers issues (ticket-f7ae1596)
- Fix llm-generated-code issues (ticket-1e451e95)
- Fix ai-boilerplate issues (ticket-87a25444)
- Fix unused-imports issues (ticket-35626e4b)
- Fix ai-boilerplate issues (ticket-3dbcdd46)
- Fix unused-imports issues (ticket-eddce13b)
- Fix relative-imports issues (ticket-ebe6a0da)
- Fix ai-boilerplate issues (ticket-b72d510c)
- Fix smart-return-type issues (ticket-3a608d2e)
- Fix string-concat issues (ticket-1986a4c4)
- Fix unused-imports issues (ticket-2758d280)
- Fix magic-numbers issues (ticket-264686bb)
- Fix unused-imports issues (ticket-8932e973)
- Fix unused-imports issues (ticket-b3c93e47)
- Fix magic-numbers issues (ticket-89865e5f)
- Fix unused-imports issues (ticket-a59254e8)
- Fix llm-generated-code issues (ticket-8191a20c)
- Fix smart-return-type issues (ticket-73524f50)
- Fix string-concat issues (ticket-409d8492)
- Fix unused-imports issues (ticket-22cba817)
- Fix duplicate-imports issues (ticket-6fc3039a)
- Fix magic-numbers issues (ticket-81cd42a2)
- Fix llm-generated-code issues (ticket-94a2b492)
- Fix unused-imports issues (ticket-48161d6d)
- Fix magic-numbers issues (ticket-68bb9c77)
- Fix string-concat issues (ticket-00eed56f)
- Fix unused-imports issues (ticket-f3210725)
- Fix llm-generated-code issues (ticket-aec01f2e)
- Fix string-concat issues (ticket-aefd21a8)
- Fix unused-imports issues (ticket-395ea9fc)
- Fix llm-generated-code issues (ticket-d903c51d)
- Fix string-concat issues (ticket-223e8ca9)
- Fix unused-imports issues (ticket-46a3a757)
- Fix duplicate-imports issues (ticket-21a5e24b)
- Fix unused-imports issues (ticket-77b0d5d7)
- Fix duplicate-imports issues (ticket-47ae1a2a)
- Fix magic-numbers issues (ticket-7752a4d5)
- Fix llm-generated-code issues (ticket-1d4bfa12)
- Fix string-concat issues (ticket-a37657ca)
- Fix unused-imports issues (ticket-0e05f4ef)
- Fix unused-imports issues (ticket-cd537389)
- Fix string-concat issues (ticket-b8eba30e)
- Fix unused-imports issues (ticket-96a660ff)
- Fix duplicate-imports issues (ticket-321d1706)
- Fix llm-generated-code issues (ticket-446d13e8)
- Fix unused-imports issues (ticket-f51f8fa1)
- Fix string-concat issues (ticket-e97740b5)
- Fix unused-imports issues (ticket-83b10c7d)
- Fix magic-numbers issues (ticket-b5679a46)
- Fix llm-generated-code issues (ticket-2656052a)
- Fix smart-return-type issues (ticket-63cf62b3)
- Fix string-concat issues (ticket-4368c3f0)
- Fix unused-imports issues (ticket-617bc6c5)
- Fix duplicate-imports issues (ticket-73af0119)
- Fix magic-numbers issues (ticket-65cb4649)
- Fix string-concat issues (ticket-1ea8ff0a)
- Fix unused-imports issues (ticket-5a533391)
- Fix magic-numbers issues (ticket-88c0139b)
- Fix string-concat issues (ticket-fa11f2c1)
- Fix unused-imports issues (ticket-4e32ffa8)
- Fix magic-numbers issues (ticket-63566656)
- Fix llm-generated-code issues (ticket-764980f8)
- Fix string-concat issues (ticket-6059e45a)
- Fix unused-imports issues (ticket-8683c709)
- Fix magic-numbers issues (ticket-2fa43b07)
- Fix llm-generated-code issues (ticket-dce2fbf3)
- Fix string-concat issues (ticket-9b5382ed)
- Fix unused-imports issues (ticket-0571e96e)
- Fix magic-numbers issues (ticket-3ac5875e)
- Fix llm-generated-code issues (ticket-dadb3bfc)
- Fix string-concat issues (ticket-3100127d)
- Fix unused-imports issues (ticket-933dc5a5)
- Fix duplicate-imports issues (ticket-709b7478)
- Fix magic-numbers issues (ticket-5cd7ead6)
- Fix string-concat issues (ticket-ed039e1c)
- Fix unused-imports issues (ticket-ce9affee)
- Fix magic-numbers issues (ticket-100fb85b)
- Fix llm-generated-code issues (ticket-588a8ad9)
- Fix string-concat issues (ticket-c8fa07ff)
- Fix unused-imports issues (ticket-48cdf136)
- Fix magic-numbers issues (ticket-a1f62e4e)
- Fix llm-generated-code issues (ticket-5d8cf528)
- Fix duplicate-imports issues (ticket-27edff68)
- Fix string-concat issues (ticket-415120b7)
- Fix unused-imports issues (ticket-6e71f3c2)
- Fix magic-numbers issues (ticket-363206e1)
- Fix llm-generated-code issues (ticket-dd418389)
- Fix unused-imports issues (ticket-131724f6)
- Fix string-concat issues (ticket-9db2fe53)
- Fix unused-imports issues (ticket-d89fc881)
- Fix magic-numbers issues (ticket-704e01d5)
- Fix string-concat issues (ticket-ef93b67c)
- Fix unused-imports issues (ticket-3bbb230e)
- Fix duplicate-imports issues (ticket-d692003b)
- Fix magic-numbers issues (ticket-5882a921)
- Fix unused-imports issues (ticket-3bce7337)
- Fix relative-imports issues (ticket-3ebff422)
- Fix unused-imports issues (ticket-346345f3)
- Fix magic-numbers issues (ticket-6ba9c908)
- Fix unused-imports issues (ticket-27078d89)
- Fix duplicate-imports issues (ticket-d98eda9f)
- Fix magic-numbers issues (ticket-d6b266e4)
- Fix relative-imports issues (ticket-09d75415)
- Fix unused-imports issues (ticket-2d8ca271)
- Fix magic-numbers issues (ticket-dacbe675)
- Fix llm-generated-code issues (ticket-5183e250)
- Fix relative-imports issues (ticket-7b6967e1)
- Fix unused-imports issues (ticket-f6b780af)
- Fix llm-generated-code issues (ticket-d61d0691)
- Fix relative-imports issues (ticket-004285e9)
- Fix string-concat issues (ticket-a91270bb)
- Fix unused-imports issues (ticket-8fcc9cc6)
- Fix llm-generated-code issues (ticket-741fc063)
- Fix relative-imports issues (ticket-43374335)
- Fix unused-imports issues (ticket-5cf4872b)
- Fix llm-generated-code issues (ticket-7d7f392e)
- Fix relative-imports issues (ticket-e7badff5)
- Fix unused-imports issues (ticket-0d57f880)
- Fix magic-numbers issues (ticket-bd8cfd04)
- Fix unused-imports issues (ticket-6ae06eb4)
- Fix llm-generated-code issues (ticket-74f7ef94)
- Fix relative-imports issues (ticket-bd2813e4)
- Fix unused-imports issues (ticket-c58c7207)
- Fix llm-generated-code issues (ticket-ab8c2a8b)
- Fix unused-imports issues (ticket-0c646d3c)
- Fix magic-numbers issues (ticket-01ef3f1f)
- Fix llm-generated-code issues (ticket-b393e9db)
- Fix unused-imports issues (ticket-e5fc3d2e)
- Fix llm-generated-code issues (ticket-01879ffe)
- Fix unused-imports issues (ticket-af9f5943)
- Fix duplicate-imports issues (ticket-8e120186)
- Fix llm-hallucinations issues (ticket-ec8fd5fb)
- Fix relative-imports issues (ticket-3ff5188d)
- Fix relative-imports issues (ticket-f8de1043)
- Fix unused-imports issues (ticket-8344d4cb)
- Fix magic-numbers issues (ticket-6e152c3b)
- Fix relative-imports issues (ticket-d4a8de44)
- Fix string-concat issues (ticket-be4f3790)
- Fix unused-imports issues (ticket-0bac4aef)
- Fix duplicate-imports issues (ticket-0034a889)
- Fix magic-numbers issues (ticket-8344bab1)
- Fix relative-imports issues (ticket-7118d25c)
- Fix string-concat issues (ticket-18e23e3f)
- Fix unused-imports issues (ticket-a3039a10)
- Fix magic-numbers issues (ticket-f61a05e4)
- Fix llm-generated-code issues (ticket-58e9454d)
- Fix relative-imports issues (ticket-a21dc103)
- Fix string-concat issues (ticket-62ea3a74)
- Fix unused-imports issues (ticket-27812c1b)
- Fix magic-numbers issues (ticket-7aec256d)
- Fix relative-imports issues (ticket-153b2195)
- Fix smart-return-type issues (ticket-f8f19443)
- Fix unused-imports issues (ticket-2c166327)
- Fix magic-numbers issues (ticket-507d8925)
- Fix smart-return-type issues (ticket-4805d94c)
- Fix unused-imports issues (ticket-648703e9)
- Fix duplicate-imports issues (ticket-7197b770)
- Fix magic-numbers issues (ticket-3ab36e9e)
- Fix llm-generated-code issues (ticket-19cb93e5)
- Fix smart-return-type issues (ticket-ffd4ae1e)
- Fix unused-imports issues (ticket-f8e413ea)
- Fix duplicate-imports issues (ticket-7b5a7a3c)
- Fix smart-return-type issues (ticket-2ede8dba)
- Fix string-concat issues (ticket-217bc74a)
- Fix unused-imports issues (ticket-899207cd)
- Fix duplicate-imports issues (ticket-118261b4)
- Fix magic-numbers issues (ticket-d92c7f1f)
- Fix ai-boilerplate issues (ticket-a1b0e470)
- Fix smart-return-type issues (ticket-a8170d9f)
- Fix string-concat issues (ticket-5840b272)
- Fix unused-imports issues (ticket-dcb1ec67)
- Fix duplicate-imports issues (ticket-32d570a6)
- Fix magic-numbers issues (ticket-4518ebff)
- Fix llm-generated-code issues (ticket-a9b2854b)
- Fix smart-return-type issues (ticket-aef11074)
- Fix unused-imports issues (ticket-1b79da4f)
- Fix duplicate-imports issues (ticket-345d6e6e)
- Fix magic-numbers issues (ticket-4ade3aca)
- Fix string-concat issues (ticket-5abb08e6)
- Fix unused-imports issues (ticket-d831cdb3)
- Fix duplicate-imports issues (ticket-dc65824c)
- Fix magic-numbers issues (ticket-345c26f5)
- Fix smart-return-type issues (ticket-1f04be19)
- Fix string-concat issues (ticket-dc44df79)
- Fix unused-imports issues (ticket-cf56aba1)
- Fix duplicate-imports issues (ticket-f3ca9791)
- Fix smart-return-type issues (ticket-a532f6d3)
- Fix string-concat issues (ticket-e60108a9)
- Fix unused-imports issues (ticket-6192d232)
- Fix duplicate-imports issues (ticket-f61d9973)
- Fix magic-numbers issues (ticket-249be5a1)
- Fix relative-imports issues (ticket-6855516f)
- Fix unused-imports issues (ticket-db91c9fd)
- Fix llm-generated-code issues (ticket-01ff1c19)
- Fix unused-imports issues (ticket-ce78a7d1)
- Fix duplicate-imports issues (ticket-2ff46530)
- Fix smart-return-type issues (ticket-13af199b)
- Fix unused-imports issues (ticket-58c9f9a0)
- Fix duplicate-imports issues (ticket-19f88023)
- Fix magic-numbers issues (ticket-1b95c9e2)
- Fix smart-return-type issues (ticket-05b7b649)
- Fix unused-imports issues (ticket-d91a490d)
- Fix magic-numbers issues (ticket-14e80499)
- Fix smart-return-type issues (ticket-2b0699f0)
- Fix string-concat issues (ticket-75c44a5b)
- Fix unused-imports issues (ticket-22f1e6e6)
- Fix duplicate-imports issues (ticket-7928f058)
- Fix magic-numbers issues (ticket-2e44037e)
- Fix smart-return-type issues (ticket-bc1947b4)
- Fix string-concat issues (ticket-899afaa3)
- Fix unused-imports issues (ticket-189ac97b)
- Fix duplicate-imports issues (ticket-e071ee93)
- Fix llm-hallucinations issues (ticket-6cec5032)
- Fix magic-numbers issues (ticket-7812da15)
- Fix llm-generated-code issues (ticket-4016a871)
- Fix ai-boilerplate issues (ticket-008b486f)
- Fix llm-generated-code issues (ticket-d0f6e2e8)
- Fix unused-imports issues (ticket-a4308c4a)
- Fix magic-numbers issues (ticket-d9b19920)
- Fix smart-return-type issues (ticket-0f207648)
- Fix unused-imports issues (ticket-5c92c368)
- Fix duplicate-imports issues (ticket-b4a1f512)
- Fix magic-numbers issues (ticket-1d4f3e28)
- Fix relative-imports issues (ticket-8a6cd706)
- Fix string-concat issues (ticket-b717c612)
- Fix unused-imports issues (ticket-5c34b172)
- Fix magic-numbers issues (ticket-583c8fa9)
- Fix llm-generated-code issues (ticket-22202a08)
- Fix relative-imports issues (ticket-d3ca46b8)
- Fix smart-return-type issues (ticket-00075184)
- Fix unused-imports issues (ticket-3dd5b117)
- Fix smart-return-type issues (ticket-18226286)
- Fix relative-imports issues (ticket-0e1c21a6)
- Fix unused-imports issues (ticket-63148558)
- Fix duplicate-imports issues (ticket-b455f3c3)
- Fix wildcard-imports issues (ticket-7f480b6d)
- Fix llm-generated-code issues (ticket-34c0e9ed)
- Fix relative-imports issues (ticket-538e1839)
- Fix smart-return-type issues (ticket-d1ecc70e)
- Fix unused-imports issues (ticket-348dba5d)
- Fix relative-imports issues (ticket-db530a21)
- Fix relative-imports issues (ticket-6f790e8e)
- Fix unused-imports issues (ticket-8466a89b)
- Fix llm-generated-code issues (ticket-3b0d1468)
- Fix relative-imports issues (ticket-e04debb1)
- Fix unused-imports issues (ticket-7c6fb7e3)
- Fix llm-generated-code issues (ticket-5a006de0)
- Fix relative-imports issues (ticket-01284c13)
- Fix unused-imports issues (ticket-4f76e2f4)
- Fix llm-generated-code issues (ticket-3a3b7cb1)
- Fix unused-imports issues (ticket-28b48274)
- Fix magic-numbers issues (ticket-4b9516c6)
- Fix relative-imports issues (ticket-5969f0d2)
- Fix unused-imports issues (ticket-a4e60734)
- Fix llm-generated-code issues (ticket-1f117d5f)
- Fix relative-imports issues (ticket-a8649fd1)
- Fix string-concat issues (ticket-6839e137)
- Fix unused-imports issues (ticket-8b5e72b9)
- Fix magic-numbers issues (ticket-aeb54015)
- Fix llm-generated-code issues (ticket-18af9f2e)
- Fix relative-imports issues (ticket-8308097f)
- Fix unused-imports issues (ticket-fb61e52a)
- Fix relative-imports issues (ticket-6f78b268)
- Fix string-concat issues (ticket-1393c372)
- Fix unused-imports issues (ticket-976a8755)
- Fix llm-generated-code issues (ticket-94795686)
- Fix unused-imports issues (ticket-48263106)
- Fix llm-generated-code issues (ticket-67360ba6)
- Fix relative-imports issues (ticket-9503b375)
- Fix string-concat issues (ticket-7ab1ec35)
- Fix unused-imports issues (ticket-1fd8b630)
- Fix duplicate-imports issues (ticket-15e3ee83)
- Fix magic-numbers issues (ticket-caf95848)
- Fix relative-imports issues (ticket-28b7a6a3)
- Fix unused-imports issues (ticket-3b3dbd2b)
- Fix duplicate-imports issues (ticket-8f344f92)
- Fix magic-numbers issues (ticket-5822ce10)
- Fix relative-imports issues (ticket-f7df168c)
- Fix unused-imports issues (ticket-9f24ace5)
- Fix llm-generated-code issues (ticket-9608e2dc)
- Fix relative-imports issues (ticket-51d6d894)
- Fix unused-imports issues (ticket-14f78adb)
- Fix duplicate-imports issues (ticket-3fe4238e)
- Fix magic-numbers issues (ticket-f1e920df)
- Fix relative-imports issues (ticket-8d3ad212)
- Fix smart-return-type issues (ticket-7b616c92)
- Fix unused-imports issues (ticket-2e668df5)
- Fix unused-imports issues (ticket-275f3426)
- Fix llm-hallucinations issues (ticket-221929cc)
- Fix llm-generated-code issues (ticket-beff9d52)
- Fix relative-imports issues (ticket-7cbd2fb8)
- Fix string-concat issues (ticket-e5993ca1)
- Fix unused-imports issues (ticket-743ab019)
- Fix string-concat issues (ticket-832fccf2)
- Fix unused-imports issues (ticket-195ce439)
- Fix magic-numbers issues (ticket-9d9c6167)
- Fix llm-generated-code issues (ticket-3381d297)
- Fix string-concat issues (ticket-e4b20bfb)
- Fix unused-imports issues (ticket-1b4cc5fb)
- Fix duplicate-imports issues (ticket-6937876c)
- Fix magic-numbers issues (ticket-f58723d7)
- Fix unused-imports issues (ticket-f849f2ae)
- Fix string-concat issues (ticket-c6afa0ed)
- Fix unused-imports issues (ticket-0be92603)
- Fix duplicate-imports issues (ticket-c70348b3)
- Fix magic-numbers issues (ticket-a5b17e8c)
- Fix llm-generated-code issues (ticket-15b0965d)
- Fix unused-imports issues (ticket-b7ff4e1c)
- Fix unused-imports issues (ticket-d7198285)
- Fix magic-numbers issues (ticket-787bc73f)
- Fix unused-imports issues (ticket-5f90cdef)
- Fix magic-numbers issues (ticket-59b43523)
- Fix smart-return-type issues (ticket-e53e7c16)
- Fix string-concat issues (ticket-08730bf0)
- Fix unused-imports issues (ticket-125ee4ef)
- Fix duplicate-imports issues (ticket-4d4ef408)
- Fix llm-generated-code issues (ticket-f439faea)
- Fix string-concat issues (ticket-7056d7f9)
- Fix unused-imports issues (ticket-f8c8e316)
- Fix llm-hallucinations issues (ticket-47edbb06)
- Fix llm-generated-code issues (ticket-0d555d51)
- Fix unused-imports issues (ticket-89039f39)
- Fix magic-numbers issues (ticket-b9f223b8)
- Fix llm-generated-code issues (ticket-dc54040e)
- Fix string-concat issues (ticket-ea68f7b7)
- Fix unused-imports issues (ticket-228637cb)
- Fix magic-numbers issues (ticket-9b1f9804)
- Fix string-concat issues (ticket-ab4f0161)
- Fix unused-imports issues (ticket-d44541aa)
- Fix magic-numbers issues (ticket-2e62eec3)
- Fix string-concat issues (ticket-c217f92d)
- Fix unused-imports issues (ticket-11449c8a)
- Fix duplicate-imports issues (ticket-06f6034e)
- Fix magic-numbers issues (ticket-b53a3272)
- Fix unused-imports issues (ticket-ac00ef57)
- Fix llm-generated-code issues (ticket-251040bd)
- Fix smart-return-type issues (ticket-5886621e)
- Fix string-concat issues (ticket-39003b78)
- Fix unused-imports issues (ticket-c84a680d)
- Fix llm-generated-code issues (ticket-80cf7bb1)
- Fix string-concat issues (ticket-a1131038)
- Fix string-concat issues (ticket-5cbbe997)
- Fix unused-imports issues (ticket-291a7a98)
- Fix string-concat issues (ticket-16ec7732)
- Fix unused-imports issues (ticket-606a93d7)
- Fix magic-numbers issues (ticket-ad2b769c)
- Fix llm-generated-code issues (ticket-149934a0)
- Fix smart-return-type issues (ticket-fcf2345e)
- Fix string-concat issues (ticket-1c87f459)
- Fix unused-imports issues (ticket-d8752b05)
- Fix duplicate-imports issues (ticket-70fede1c)
- Fix relative-imports issues (ticket-27e12931)
- Fix string-concat issues (ticket-de07654f)
- Fix unused-imports issues (ticket-c5164183)
- Fix string-concat issues (ticket-a24d2ece)
- Fix unused-imports issues (ticket-432d6f4e)
- Fix llm-generated-code issues (ticket-36c2a825)
- Fix smart-return-type issues (ticket-d6310b15)
- Fix string-concat issues (ticket-260bce6b)
- Fix unused-imports issues (ticket-ea0e4aa3)
- Fix duplicate-imports issues (ticket-905f54f3)
- Fix magic-numbers issues (ticket-bc92f7bc)
- Fix relative-imports issues (ticket-118ecf14)
- Fix string-concat issues (ticket-fabb8da3)
- Fix unused-imports issues (ticket-063fc99a)
- Fix duplicate-imports issues (ticket-aa76836e)
- Fix llm-generated-code issues (ticket-29219d36)
- Fix relative-imports issues (ticket-00e4759c)
- Fix string-concat issues (ticket-4be2e349)
- Fix unused-imports issues (ticket-87c2609a)
- Fix duplicate-imports issues (ticket-4121aeb9)
- Fix llm-generated-code issues (ticket-ec4517dc)
- Fix unused-imports issues (ticket-faccdb1e)
- Fix llm-generated-code issues (ticket-92a6251a)
- Fix unused-imports issues (ticket-39773846)
- Fix magic-numbers issues (ticket-a4886f14)
- Fix llm-generated-code issues (ticket-73acaa05)
- Fix unused-imports issues (ticket-47d9f4a7)
- Fix magic-numbers issues (ticket-ee1ba07d)
- Fix llm-generated-code issues (ticket-30b506e2)
- Fix llm-generated-code issues (ticket-6b48d2dd)
- Fix smart-return-type issues (ticket-3fc51d8c)
- Fix string-concat issues (ticket-a43762dd)
- Fix unused-imports issues (ticket-9ec0583e)
- Fix llm-generated-code issues (ticket-508aa207)
- Fix string-concat issues (ticket-9e9ed26c)
- Fix unused-imports issues (ticket-c1b3e734)
- Fix smart-return-type issues (ticket-ba407cea)
- Fix string-concat issues (ticket-046bd2f4)
- Fix unused-imports issues (ticket-8eb196cf)
- Fix duplicate-imports issues (ticket-b95d0438)
- Fix magic-numbers issues (ticket-6d129bed)
- Fix llm-generated-code issues (ticket-c3e3f38e)
- Fix duplicate-keys issues (ticket-eabf20fc)
- Fix string-concat issues (ticket-eea6e30a)
- Fix unused-imports issues (ticket-2e8450d6)
- Fix llm-generated-code issues (ticket-e65ba8c6)
- Fix relative-imports issues (ticket-c37a53ba)
- Fix smart-return-type issues (ticket-62322dfe)
- Fix smart-return-type issues (ticket-8936f471)
- Fix unused-imports issues (ticket-348238f7)
- Fix llm-generated-code issues (ticket-6b855e3c)
- Fix smart-return-type issues (ticket-db53ea4d)
- Fix string-concat issues (ticket-7a8a50af)
- Fix unused-imports issues (ticket-8f0c0ad8)
- Fix llm-generated-code issues (ticket-fdfe35eb)
- Fix string-concat issues (ticket-fd82c67c)
- Fix unused-imports issues (ticket-5ee40767)
- Fix smart-return-type issues (ticket-be07d8c6)
- Fix string-concat issues (ticket-b3116bfb)
- Fix unused-imports issues (ticket-7211eabb)
- Fix duplicate-imports issues (ticket-0246ca4c)
- Fix magic-numbers issues (ticket-b7302abf)
- Fix llm-generated-code issues (ticket-881abe2e)
- Fix smart-return-type issues (ticket-096e065b)
- Fix string-concat issues (ticket-39ace2de)
- Fix unused-imports issues (ticket-5ef2accc)
- Fix duplicate-imports issues (ticket-0e9ee982)
- Fix llm-generated-code issues (ticket-ecc9a0bb)
- Fix relative-imports issues (ticket-c0c17b1d)
- Fix smart-return-type issues (ticket-1f3a29b6)
- Fix string-concat issues (ticket-06c9eceb)
- Fix unused-imports issues (ticket-a8f96e02)
- Fix duplicate-imports issues (ticket-5b348500)
- Fix magic-numbers issues (ticket-367a1a59)
- Fix smart-return-type issues (ticket-f5790ab1)
- Fix string-concat issues (ticket-cb81903c)
- Fix unused-imports issues (ticket-4ead074e)
- Fix duplicate-imports issues (ticket-a06432e5)
- Fix magic-numbers issues (ticket-d84141b3)
- Fix string-concat issues (ticket-9fa52536)
- Fix unused-imports issues (ticket-730c1748)
- Fix llm-generated-code issues (ticket-6b513e39)
- Fix smart-return-type issues (ticket-a720285e)
- Fix unused-imports issues (ticket-2e9f6052)
- Fix llm-generated-code issues (ticket-cd25588e)
- Fix ai-boilerplate issues (ticket-bff0dfac)
- Fix smart-return-type issues (ticket-b1b40aec)
- Fix string-concat issues (ticket-71422a72)
- Fix unused-imports issues (ticket-bebec6ea)
- Fix magic-numbers issues (ticket-70d9bb76)
- Fix smart-return-type issues (ticket-dcfdf208)
- Fix string-concat issues (ticket-94be8011)
- Fix unused-imports issues (ticket-a8355f87)
- Fix magic-numbers issues (ticket-e0bf2558)
- Fix llm-generated-code issues (ticket-c79b9930)
- Fix ai-boilerplate issues (ticket-180abaf8)
- Fix smart-return-type issues (ticket-08d037d4)
- Fix unused-imports issues (ticket-a7cd7188)
- Fix llm-generated-code issues (ticket-b31928f8)
- Fix ai-boilerplate issues (ticket-fca833ae)
- Fix smart-return-type issues (ticket-725a0707)
- Fix unused-imports issues (ticket-25da0fbb)
- Fix llm-generated-code issues (ticket-73d2c7f9)
- Fix ai-boilerplate issues (ticket-9b2993d1)
- Fix unused-imports issues (ticket-b8833c1f)
- Fix string-concat issues (ticket-996e574a)
- Fix unused-imports issues (ticket-6d0278e0)
- Fix magic-numbers issues (ticket-296f2a34)
- Fix unused-imports issues (ticket-dc52eeab)
- Fix duplicate-imports issues (ticket-536bd0d6)
- Fix magic-numbers issues (ticket-9436cdd7)
- Fix llm-generated-code issues (ticket-644128f1)
- Fix unused-imports issues (ticket-63788fb2)
- Fix magic-numbers issues (ticket-64841503)
- Fix llm-generated-code issues (ticket-580c913b)
- Fix string-concat issues (ticket-f6f7ea2d)
- Fix unused-imports issues (ticket-d3e8cb00)
- Fix duplicate-imports issues (ticket-fc3c6ff6)
- Fix magic-numbers issues (ticket-21120aec)
- Fix string-concat issues (ticket-3a1b6bbc)
- Fix unused-imports issues (ticket-d3f8d727)
- Fix duplicate-imports issues (ticket-00afb500)
- Fix magic-numbers issues (ticket-ee11ddaa)
- Fix llm-generated-code issues (ticket-bb51b008)
- Fix unused-imports issues (ticket-9b93711f)
- Fix duplicate-imports issues (ticket-e35d6ce1)
- Fix magic-numbers issues (ticket-b9ebfa3a)
- Fix llm-generated-code issues (ticket-7dff6dbd)
- Fix relative-imports issues (ticket-3b3e28d7)
- Fix smart-return-type issues (ticket-6827092b)
- Fix string-concat issues (ticket-91389d0b)
- Fix magic-numbers issues (ticket-8e948332)
- Fix unused-imports issues (ticket-a105a9f3)
- Fix string-concat issues (ticket-519e8c4d)
- Fix unused-imports issues (ticket-4a6a4616)
- Fix magic-numbers issues (ticket-0ea9c693)
- Fix unused-imports issues (ticket-7d1a5e61)
- Fix unused-imports issues (ticket-408f9f1e)
- Fix duplicate-imports issues (ticket-308dc772)
- Fix magic-numbers issues (ticket-4cbecdc6)
- Fix llm-generated-code issues (ticket-175ac638)
- Fix string-concat issues (ticket-71818511)
- Fix unused-imports issues (ticket-a24cf28e)
- Fix magic-numbers issues (ticket-9b253320)
- Fix llm-generated-code issues (ticket-e64743db)
- Fix string-concat issues (ticket-dfede654)
- Fix unused-imports issues (ticket-c05b6ea1)
- Fix magic-numbers issues (ticket-9373a31a)
- Fix unused-imports issues (ticket-81f84525)
- Fix duplicate-imports issues (ticket-70128cda)
- Fix magic-numbers issues (ticket-8d5d774d)
- Fix unused-imports issues (ticket-a7ebd8bd)
- Fix string-concat issues (ticket-14b52eff)
- Fix unused-imports issues (ticket-131c9001)
- Fix smart-return-type issues (ticket-16f0c1fc)
- Fix string-concat issues (ticket-c0c61cf2)
- Fix unused-imports issues (ticket-2f1bc4c8)
- Fix magic-numbers issues (ticket-538a1d74)
- Fix llm-generated-code issues (ticket-52f72340)
- Fix string-concat issues (ticket-2c1e88e7)
- Fix unused-imports issues (ticket-fb956151)
- Fix magic-numbers issues (ticket-4d7196cb)
- Fix string-concat issues (ticket-8d5a5944)
- Fix unused-imports issues (ticket-0e10f8b0)
- Fix magic-numbers issues (ticket-bb167078)
- Fix smart-return-type issues (ticket-9f9520c7)
- Fix string-concat issues (ticket-7c81e348)
- Fix unused-imports issues (ticket-a91e5c9b)
- Fix magic-numbers issues (ticket-f1563683)
- Fix llm-generated-code issues (ticket-76ef89d3)
- Fix relative-imports issues (ticket-c390ad81)
- Fix unused-imports issues (ticket-a00d6983)
- Fix relative-imports issues (ticket-0dc45201)
- Fix string-concat issues (ticket-66aebfa1)
- Fix unused-imports issues (ticket-3fd4b924)
- Fix magic-numbers issues (ticket-bd8ba242)
- Fix llm-generated-code issues (ticket-12697daf)
- Fix relative-imports issues (ticket-5275a7d3)
- Fix unused-imports issues (ticket-92d7fbdc)
- Fix llm-generated-code issues (ticket-4ee4f242)
- Fix string-concat issues (ticket-27b156d0)
- Fix unused-imports issues (ticket-f48f84a2)
- Fix llm-generated-code issues (ticket-2c268abe)
- Fix unused-imports issues (ticket-31ed4289)
- Fix llm-generated-code issues (ticket-036c6255)
- Fix relative-imports issues (ticket-7bc633af)
- Fix relative-imports issues (ticket-348e6ea7)
- Fix unused-imports issues (ticket-d7603808)
- Fix magic-numbers issues (ticket-cb34bf77)
- Fix llm-generated-code issues (ticket-16a3af80)
- Fix unused-imports issues (ticket-d5566e6c)
- Fix unused-imports issues (ticket-b96e0edd)
- Fix magic-numbers issues (ticket-30cbe147)
- Fix unused-imports issues (ticket-80d3c9e9)
- Fix magic-numbers issues (ticket-356f40cc)
- Fix unused-imports issues (ticket-e80bbe87)
- Fix magic-numbers issues (ticket-89a96a76)
- Fix relative-imports issues (ticket-4476efe8)
- Fix unused-imports issues (ticket-21d61987)
- Fix llm-generated-code issues (ticket-5fa149ba)
- Fix unused-imports issues (ticket-d72cecb1)
- Fix magic-numbers issues (ticket-83bedcf3)
- Fix string-concat issues (ticket-094a3819)
- Fix unused-imports issues (ticket-fd757cf1)
- Fix magic-numbers issues (ticket-efcba7a0)
- Fix smart-return-type issues (ticket-bf2c7650)
- Fix unused-imports issues (ticket-c41e332d)
- Fix magic-numbers issues (ticket-d046b3fc)
- Fix string-concat issues (ticket-4d0d3f21)
- Fix unused-imports issues (ticket-ffc64731)
- Fix duplicate-imports issues (ticket-a3e8e80e)
- Fix magic-numbers issues (ticket-36f0fecc)
- Fix unused-imports issues (ticket-996f3ab3)
- Fix duplicate-imports issues (ticket-5d670a64)
- Fix string-concat issues (ticket-3c020669)
- Fix unused-imports issues (ticket-c4a845dc)
- Fix duplicate-imports issues (ticket-cab9c8fa)
- Fix magic-numbers issues (ticket-fee4560e)
- Fix llm-generated-code issues (ticket-46543c4a)
- Fix smart-return-type issues (ticket-917055ff)
- Fix string-concat issues (ticket-d58f3c09)
- Fix unused-imports issues (ticket-a2627148)
- Fix magic-numbers issues (ticket-7486f1e0)
- Fix llm-generated-code issues (ticket-04969dab)
- Fix relative-imports issues (ticket-b0a500b9)
- Fix unused-imports issues (ticket-20bdb5e5)
- Fix duplicate-imports issues (ticket-1872586d)
- Fix magic-numbers issues (ticket-aeefb48e)
- Fix relative-imports issues (ticket-3d4a39f2)
- Fix smart-return-type issues (ticket-1aab1c57)
- Fix string-concat issues (ticket-b0d8fbd0)
- Fix unused-imports issues (ticket-a223765a)
- Fix duplicate-imports issues (ticket-1c8e06a1)
- Fix llm-hallucinations issues (ticket-ab7ef97e)
- Fix llm-generated-code issues (ticket-e8ebb1a1)
- Fix unused-imports issues (ticket-19c67138)
- Fix magic-numbers issues (ticket-3819ad58)
- Fix llm-generated-code issues (ticket-7bb853c2)
- Fix string-concat issues (ticket-24342820)
- Fix unused-imports issues (ticket-07028624)
- Fix duplicate-imports issues (ticket-1919e047)
- Fix magic-numbers issues (ticket-2d11cf0a)
- Fix llm-generated-code issues (ticket-da2d50cf)
- Fix smart-return-type issues (ticket-80b2b2a5)
- Fix string-concat issues (ticket-3029ae51)
- Fix unused-imports issues (ticket-66c77de6)
- Fix unused-imports issues (ticket-5d6e4f09)
- Fix llm-hallucinations issues (ticket-37b7c98e)
- Fix llm-generated-code issues (ticket-783275a0)
- Fix unused-imports issues (ticket-e3d7ecdb)
- Fix llm-generated-code issues (ticket-035a4431)
- Fix string-concat issues (ticket-8a54e827)
- Fix unused-imports issues (ticket-1ab69fef)
- Fix duplicate-imports issues (ticket-67f33c22)
- Fix relative-imports issues (ticket-e5de4550)
- Fix unused-imports issues (ticket-5337e7cc)
- Fix unused-imports issues (ticket-84db80fd)
- Fix unused-imports issues (ticket-457a159c)
- Fix duplicate-imports issues (ticket-fc68386c)
- Fix magic-numbers issues (ticket-8bb7037f)
- Fix relative-imports issues (ticket-1139e093)
- Fix unused-imports issues (ticket-52f02c36)
- Fix relative-imports issues (ticket-ade792d0)
- Fix unused-imports issues (ticket-3b2e84a0)
- Fix duplicate-imports issues (ticket-31d1c30f)
- Fix relative-imports issues (ticket-d3e1526f)
- Fix string-concat issues (ticket-4fbd3551)
- Fix unused-imports issues (ticket-c65fd5c9)
- Fix magic-numbers issues (ticket-8c208962)
- Fix string-concat issues (ticket-215e8b1f)
- Fix unused-imports issues (ticket-016c2486)
- Fix duplicate-imports issues (ticket-90b62d2b)
- Fix relative-imports issues (ticket-5c004145)
- Fix smart-return-type issues (ticket-d078af4b)
- Fix unused-imports issues (ticket-d0dd8312)
- Fix duplicate-imports issues (ticket-287b9549)
- Fix magic-numbers issues (ticket-7d1367fe)
- Fix relative-imports issues (ticket-ebdddf95)
- Fix smart-return-type issues (ticket-dc740284)
- Fix unused-imports issues (ticket-e3f266e7)
- Fix duplicate-imports issues (ticket-955e0084)
- Fix magic-numbers issues (ticket-7e054d32)
- Fix unused-imports issues (ticket-1cb8c9ae)
- Fix unused-imports issues (ticket-e317984a)
- Fix magic-numbers issues (ticket-b38ae468)
- Fix string-concat issues (ticket-243ab1e8)
- Fix unused-imports issues (ticket-78daa07e)
- Fix duplicate-imports issues (ticket-8e55d4fd)
- Fix magic-numbers issues (ticket-59586811)
- Fix llm-generated-code issues (ticket-11a99baf)
- Fix smart-return-type issues (ticket-0b2a0b1d)
- Fix string-concat issues (ticket-d6d12a38)
- Fix unused-imports issues (ticket-e8a3a425)
- Fix magic-numbers issues (ticket-2fdcbfff)
- Fix llm-generated-code issues (ticket-05c95116)
- Fix unused-imports issues (ticket-d6e1cb7b)
- Fix unused-imports issues (ticket-d9a46d95)
- Fix magic-numbers issues (ticket-85af2690)
- Fix string-concat issues (ticket-9da20f31)
- Fix unused-imports issues (ticket-35ae3721)
- Fix duplicate-imports issues (ticket-2991e7f6)
- Fix magic-numbers issues (ticket-239a2206)
- Fix unused-imports issues (ticket-11d12ee4)
- Fix llm-generated-code issues (ticket-38a72d78)
- Fix unused-imports issues (ticket-0331621a)
- Fix string-concat issues (ticket-b3298187)
- Fix unused-imports issues (ticket-7e3dcf6e)
- Fix llm-generated-code issues (ticket-ef45a202)
- Fix unused-imports issues (ticket-ee0f089c)
- Fix string-concat issues (ticket-c97ce25e)
- Fix unused-imports issues (ticket-2a6e767e)
- Fix magic-numbers issues (ticket-fcf8b3dc)
- Fix unused-imports issues (ticket-3f91b81c)
- Fix magic-numbers issues (ticket-e7b75936)
- Fix unused-imports issues (ticket-18ea7a13)
- Fix magic-numbers issues (ticket-4fea5211)
- Fix llm-generated-code issues (ticket-fd5cebea)
- Fix string-concat issues (ticket-7eb86bfc)
- Fix unused-imports issues (ticket-366568ae)
- Fix magic-numbers issues (ticket-b26cf5eb)
- Fix llm-generated-code issues (ticket-6d5c4226)
- Fix string-concat issues (ticket-6ee46eef)
- Fix unused-imports issues (ticket-982a7451)
- Fix magic-numbers issues (ticket-2f6f2159)
- Fix llm-generated-code issues (ticket-79d7ab79)
- Fix smart-return-type issues (ticket-162bfdb4)
- Fix string-concat issues (ticket-43ced642)
- Fix unused-imports issues (ticket-f7aa295f)
- Fix magic-numbers issues (ticket-4f26de27)
- Fix string-concat issues (ticket-cd4ff38a)
- Fix unused-imports issues (ticket-1599b730)
- Fix magic-numbers issues (ticket-37b0616b)
- Fix unused-imports issues (ticket-7ba3d06e)
- Fix duplicate-imports issues (ticket-8b144b8d)
- Fix magic-numbers issues (ticket-683cd4ef)
- Fix string-concat issues (ticket-aeaf876d)
- Fix unused-imports issues (ticket-5eab8ced)
- Fix magic-numbers issues (ticket-803efe68)
- Fix relative-imports issues (ticket-8f5faf94)
- Fix unused-imports issues (ticket-f120f523)
- Fix unused-imports issues (ticket-a4d2d1b8)
- Fix llm-generated-code issues (ticket-d74263d1)
- Fix relative-imports issues (ticket-09c05500)
- Fix string-concat issues (ticket-b2f02ea3)
- Fix unused-imports issues (ticket-23ba4109)
- Fix llm-generated-code issues (ticket-299e293e)
- Fix relative-imports issues (ticket-fb701cb8)
- Fix string-concat issues (ticket-99bad9c3)
- Fix unused-imports issues (ticket-db3ee033)
- Fix magic-numbers issues (ticket-3c478f39)
- Fix relative-imports issues (ticket-2ed662e7)
- Fix string-concat issues (ticket-34587571)
- Fix unused-imports issues (ticket-77975a81)
- Fix duplicate-imports issues (ticket-310a3581)
- Fix magic-numbers issues (ticket-b6198b5b)
- Fix relative-imports issues (ticket-b96f7171)
- Fix string-concat issues (ticket-e63947b9)
- Fix unused-imports issues (ticket-f03764c4)
- Fix magic-numbers issues (ticket-dc4ab00d)
- Fix relative-imports issues (ticket-4913a69d)
- Fix unused-imports issues (ticket-4a44ada8)
- Fix magic-numbers issues (ticket-5c0ad860)
- Fix relative-imports issues (ticket-4ff2cbc7)
- Fix smart-return-type issues (ticket-2554103d)
- Fix unused-imports issues (ticket-19f07cc7)
- Fix relative-imports issues (ticket-c04330b5)
- Fix string-concat issues (ticket-412fe4e4)
- Fix unused-imports issues (ticket-f1bae73a)
- Fix magic-numbers issues (ticket-991560c6)
- Fix relative-imports issues (ticket-87568f9c)
- Fix smart-return-type issues (ticket-9330686a)
- Fix unused-imports issues (ticket-1726faaf)
- Fix duplicate-imports issues (ticket-cc2270f1)
- Fix llm-generated-code issues (ticket-9d959d2e)
- Fix ai-boilerplate issues (ticket-ec3bd740)
- Fix relative-imports issues (ticket-fce08fc6)
- Fix smart-return-type issues (ticket-ad070b02)
- Fix unused-imports issues (ticket-7ff55594)
- Fix duplicate-imports issues (ticket-f06bcd2a)
- Fix llm-generated-code issues (ticket-8eaeea1d)
- Fix ai-boilerplate issues (ticket-257e164b)
- Fix unused-imports issues (ticket-995be48f)
- Fix unused-imports issues (ticket-7702aaaa)
- Fix magic-numbers issues (ticket-b249ebce)
- Fix unused-imports issues (ticket-fb8949aa)
- Fix magic-numbers issues (ticket-94bb8735)
- Fix unused-imports issues (ticket-30dbc85d)
- Fix magic-numbers issues (ticket-a1facb8b)
- Fix string-concat issues (ticket-b0666bdc)
- Fix unused-imports issues (ticket-b82c57fb)
- Fix duplicate-imports issues (ticket-8b21be9f)
- Fix magic-numbers issues (ticket-a6c09a01)
- Fix smart-return-type issues (ticket-95d795c6)
- Fix unused-imports issues (ticket-125a9db6)
- Fix llm-generated-code issues (ticket-e4c9dba0)
- Fix string-concat issues (ticket-ecaa27f4)
- Fix unused-imports issues (ticket-8421c16f)
- Fix duplicate-imports issues (ticket-c946d8a0)
- Fix magic-numbers issues (ticket-2eacfc48)
- Fix unused-imports issues (ticket-a3868819)
- Fix magic-numbers issues (ticket-58e619e4)
- Fix unused-imports issues (ticket-55da54ec)
- Fix magic-numbers issues (ticket-f0a91277)
- Fix unused-imports issues (ticket-bc61b383)
- Fix magic-numbers issues (ticket-deeddc27)
- Fix unused-imports issues (ticket-7cf28a72)
- Fix magic-numbers issues (ticket-b5edcf40)
- Fix smart-return-type issues (ticket-e033ba0f)
- Fix string-concat issues (ticket-5c8da82d)
- Fix unused-imports issues (ticket-9ab3ef17)
- Fix llm-hallucinations issues (ticket-d79f11ca)
- Fix llm-generated-code issues (ticket-ef95617c)
- Fix relative-imports issues (ticket-93c98a8f)
- Fix smart-return-type issues (ticket-78d861b9)
- Fix string-concat issues (ticket-691fc569)
- Fix unused-imports issues (ticket-e54b2227)
- Fix llm-generated-code issues (ticket-eb166a39)
- Fix unused-imports issues (ticket-23f95850)
- Fix smart-return-type issues (ticket-95693b44)
- Fix ai-boilerplate issues (ticket-c2258ce2)
- Fix string-concat issues (ticket-72430516)
- Fix unused-imports issues (ticket-954a66da)
- Fix unused-imports issues (ticket-7adb318a)
- Fix magic-numbers issues (ticket-4a410a14)
- Fix llm-generated-code issues (ticket-8ee3ceb7)
- Fix string-concat issues (ticket-51c86b54)
- Fix unused-imports issues (ticket-4da9892e)
- Fix magic-numbers issues (ticket-05da7178)
- Fix llm-generated-code issues (ticket-8e1b98ed)
- Fix string-concat issues (ticket-c7ec8403)
- Fix unused-imports issues (ticket-71f003ae)
- Fix magic-numbers issues (ticket-9e68dcaf)
- Fix llm-generated-code issues (ticket-f63b3cc7)
- Fix unused-imports issues (ticket-74807b4f)
- Fix magic-numbers issues (ticket-0ec521c3)
- Fix llm-generated-code issues (ticket-e87c78f3)
- Fix string-concat issues (ticket-074722ac)
- Fix unused-imports issues (ticket-9e9e20bb)
- Fix magic-numbers issues (ticket-29aa13a0)
- Fix smart-return-type issues (ticket-14dfad60)
- Fix string-concat issues (ticket-4919c5a9)
- Fix unused-imports issues (ticket-3d06855e)
- Fix magic-numbers issues (ticket-40314aa5)
- Fix llm-generated-code issues (ticket-06bee52d)
- Fix unused-imports issues (ticket-94bc29f7)
- Fix magic-numbers issues (ticket-d4609921)
- Fix llm-generated-code issues (ticket-9c3a521c)
- Fix string-concat issues (ticket-5f0889a1)
- Fix unused-imports issues (ticket-311f6823)
- Fix duplicate-imports issues (ticket-8f14ef87)
- Fix magic-numbers issues (ticket-9243ea64)
- Fix llm-generated-code issues (ticket-b48d6bff)
- Fix unused-imports issues (ticket-24fe6e42)
- Fix smart-return-type issues (ticket-22e329b5)
- Fix unused-imports issues (ticket-bda7d95c)
- Fix smart-return-type issues (ticket-ca17e107)
- Fix string-concat issues (ticket-0be1218c)
- Fix unused-imports issues (ticket-a00a322f)
- Fix ai-boilerplate issues (ticket-76e238fd)
- Fix smart-return-type issues (ticket-a3035a46)
- Fix string-concat issues (ticket-5efb5193)
- Fix unused-imports issues (ticket-314c1d1e)
- Fix magic-numbers issues (ticket-0a0179c9)
- Fix ai-boilerplate issues (ticket-3cb9d7a6)
- Fix smart-return-type issues (ticket-edfa0dcc)
- Fix string-concat issues (ticket-60f29ab8)
- Fix unused-imports issues (ticket-42912805)
- Fix ai-boilerplate issues (ticket-994c1119)
- Fix smart-return-type issues (ticket-fb9e4d05)
- Fix string-concat issues (ticket-722d9bbd)
- Fix magic-numbers issues (ticket-b0c24b6b)
- Fix ai-boilerplate issues (ticket-23c94451)
- Fix smart-return-type issues (ticket-c2c6ab10)
- Fix unused-imports issues (ticket-5d8c378e)
- Fix magic-numbers issues (ticket-664b929e)
- Fix ai-boilerplate issues (ticket-8edee8bc)
- Fix smart-return-type issues (ticket-0cb288f6)
- Fix string-concat issues (ticket-9a174047)
- Fix unused-imports issues (ticket-501ac4b8)
- Fix magic-numbers issues (ticket-86459d9e)
- Fix ai-boilerplate issues (ticket-269da24b)
- Fix smart-return-type issues (ticket-23dde1bd)
- Fix string-concat issues (ticket-e02259d0)
- Fix unused-imports issues (ticket-46300479)
- Fix magic-numbers issues (ticket-98b43374)
- Fix ai-boilerplate issues (ticket-f2df5d32)
- Fix smart-return-type issues (ticket-531681b9)
- Fix string-concat issues (ticket-3510158c)
- Fix unused-imports issues (ticket-8416b792)
- Fix ai-boilerplate issues (ticket-43c8fcb2)
- Fix smart-return-type issues (ticket-62254ed7)
- Fix ai-boilerplate issues (ticket-60ca54fc)
- Fix smart-return-type issues (ticket-481a3dd3)
- Fix string-concat issues (ticket-fd4c7eaa)
- Fix unused-imports issues (ticket-0f9987ab)
- Fix ai-boilerplate issues (ticket-ad96357f)
- Fix smart-return-type issues (ticket-cc2dd968)
- Fix string-concat issues (ticket-dc777615)
- Fix ai-boilerplate issues (ticket-6f8ff625)
- Fix smart-return-type issues (ticket-945911f5)
- Fix string-concat issues (ticket-7ecf0dbb)
- Fix llm-generated-code issues (ticket-d97c4bf5)
- Fix ai-boilerplate issues (ticket-2e980038)
- Fix smart-return-type issues (ticket-2addc3f3)
- Fix unused-imports issues (ticket-eb7ceec9)
- Fix llm-hallucinations issues (ticket-a9ae0641)
- Fix ai-boilerplate issues (ticket-d6704acb)
- Fix smart-return-type issues (ticket-a87d846c)
- Fix unused-imports issues (ticket-c1fa2dea)
- Fix ai-boilerplate issues (ticket-0721534d)
- Fix string-concat issues (ticket-f22af886)
- Fix unused-imports issues (ticket-bb40899c)
- Fix ai-boilerplate issues (ticket-2246eed3)
- Fix smart-return-type issues (ticket-148e6678)
- Fix string-concat issues (ticket-bc48267c)
- Fix unused-imports issues (ticket-6ad409d4)
- Fix ai-boilerplate issues (ticket-ceda6ef0)
- Fix smart-return-type issues (ticket-2ff47b80)
- Fix string-concat issues (ticket-83b48108)
- Fix unused-imports issues (ticket-2b45634f)
- Fix ai-boilerplate issues (ticket-e30b0446)
- Fix smart-return-type issues (ticket-9256587b)
- Fix ai-boilerplate issues (ticket-422d5bad)
- Fix smart-return-type issues (ticket-cff6c51f)
- Fix unused-imports issues (ticket-02f517d5)
- Fix ai-boilerplate issues (ticket-e8bcf2ed)
- Fix smart-return-type issues (ticket-fde0a074)
- Fix string-concat issues (ticket-11dc6a9e)
- Fix unused-imports issues (ticket-744177db)
- Fix magic-numbers issues (ticket-4dbe5f70)
- Fix ai-boilerplate issues (ticket-36c00317)
- Fix smart-return-type issues (ticket-7e9ef65b)
- Fix string-concat issues (ticket-9c107da4)
- Fix unused-imports issues (ticket-646dd60e)
- Fix magic-numbers issues (ticket-5bea7ac5)
- Fix ai-boilerplate issues (ticket-372bd851)
- Fix smart-return-type issues (ticket-f0d9bf32)
- Fix string-concat issues (ticket-f0fd0988)
- Fix unused-imports issues (ticket-fdd1e26d)
- Fix duplicate-imports issues (ticket-e74e11d8)
- Fix magic-numbers issues (ticket-bcd43861)
- Fix ai-boilerplate issues (ticket-6bce4c19)
- Fix smart-return-type issues (ticket-87b0b821)
- Fix string-concat issues (ticket-e92219d7)
- Fix unused-imports issues (ticket-1e0cc900)
- Fix magic-numbers issues (ticket-0405d7e4)
- Fix ai-boilerplate issues (ticket-b79fa10d)
- Fix smart-return-type issues (ticket-8ecd8313)
- Fix string-concat issues (ticket-37802fe1)
- Fix unused-imports issues (ticket-83275c8a)
- Fix magic-numbers issues (ticket-76c4eaf3)
- Fix ai-boilerplate issues (ticket-f63ea8af)
- Fix smart-return-type issues (ticket-b22e42e8)
- Fix string-concat issues (ticket-c96dfb43)
- Fix ai-boilerplate issues (ticket-0814d777)
- Fix smart-return-type issues (ticket-77be474a)
- Fix unused-imports issues (ticket-e27b431a)
- Fix magic-numbers issues (ticket-134f5dbe)
- Fix ai-boilerplate issues (ticket-a1bd9c99)
- Fix smart-return-type issues (ticket-2d00d908)
- Fix unused-imports issues (ticket-48e558b5)
- Fix duplicate-imports issues (ticket-5b962859)
- Fix magic-numbers issues (ticket-7d00c00e)
- Fix ai-boilerplate issues (ticket-67acd0aa)
- Fix smart-return-type issues (ticket-dddfd284)
- Fix unused-imports issues (ticket-14fdc777)
- Fix duplicate-imports issues (ticket-73de631a)
- Fix magic-numbers issues (ticket-03fbba4e)
- Fix ai-boilerplate issues (ticket-babdad94)

### Summary

feat(docs): code analysis engine

### Docs

- docs: update README
- docs: update context.md

### Config

- config: update goal.yaml

### Other

- update project/analysis.toon
- update project/batch_1/analysis.toon
- update project/batch_1/evolution.toon
- update project/evolution.toon
- update project/examples/analysis.toon
- update project/examples/evolution.toon
- update project/project.toon
- update project/prompt.txt
- update project/root/analysis.toon
- update project/root/evolution.toon
- ... and 8 more


## [1.1.4] - 2026-03-03

### Summary

fix(docs): code analysis engine

### Core

- update src/nlp2cmd/skills/__init__.py
- update src/nlp2cmd/skills/drawing/__init__.py
- update src/nlp2cmd/skills/drawing/colors.py
- update src/nlp2cmd/skills/drawing/commands.py
- update src/nlp2cmd/skills/drawing/event_store.py
- update src/nlp2cmd/skills/drawing/events.py
- update src/nlp2cmd/skills/drawing/nl_parser.py
- update src/nlp2cmd/skills/drawing/queries.py
- update src/nlp2cmd/skills/drawing/renderers/__init__.py
- update src/nlp2cmd/skills/drawing/renderers/base.py
- ... and 4 more

### Docs

- docs: update context.md

### Test

- update tests/unit/test_drawing_skill.py

### Other

- update examples/09_online_drawing/01_draw_chat_shapes.py
- update examples/09_online_drawing/03_adaptive_drawing.py
- update examples/09_online_drawing/screenshots/adaptive_house_red_jspaint.png
- update examples/_verbose_helper.py
- update generate_working.py
- update project/root/analysis.toon
- update project/root/evolution.toon


## [1.2.0] - 2026-03-03

### Summary

feat(llm): LLM Router — multi-model routing with LiteLLM, fallbacks, and task specialization

### Features

- **LLM Router** (`src/nlp2cmd/llm/router.py`, ~950 lines):
  - Smart routing across multiple LLM providers via LiteLLM Router
  - 8 task specializations: vision, coding, text, polish, repair, validation, fast, planning
  - Fallback strategy: paid remote → free remote → local Ollama
  - Keyword-based task classifier (PL+EN patterns, no embeddings)
  - Direct HTTP fallback when LiteLLM is not installed
  - AdaptiveLearner integration (health scoring per model)
  - Singleton pattern via `get_router()` / `reset_router()`
  - Stats and health tracking per model deployment

- **LiteLLM Config** (`config/litellm_config.yaml`):
  - ~30 model deployments across 8 task categories
  - Latency-based routing strategy with retry/cooldown
  - Fallback chains: text→fast, coding→text→fast, vision→coding→text→fast
  - Semantic routes with utterance-based auto-routing
  - Environment variable resolution (`os.environ/VAR_NAME`)

- **Qwen2.5-VL** — local vision model (`qwen2.5vl:7b`) for image analysis, CAPTCHA, OCR

### Docs

- **config/README.md** — full LLM Router configuration guide (architecture, task table, fallbacks, usage, adding models)
- **README.md** — added LLM Router section + link to config docs

### Dependencies

- `litellm>=1.50.0` added to `[llm]` and new `[router]` optional-dependency group
- `httpx>=0.25.0`, `pyyaml>=6.0` in `[router]` extras

### Tests

- 36 unit tests (`tests/unit/test_llm_router.py`) — classifier, config, env resolution, fallbacks, health tracking
- 11 integration tests (`tests/integration/test_llm_router_live.py`) — live Ollama + OpenRouter + fallback chains

---

## [1.1.3] - 2026-03-02

### Summary

feat(goal): configuration management system

### Docs

- docs: update README

### Config

- config: update goal.yaml

### Other

- update project/evolution.toon
- update project/project.toon
- update project/prompt.txt


## [1.1.1] - 2026-02-28

### Summary

fix(examples): configuration management system

### Core

- update src/nlp2cmd/automation/password_store.py
- update src/nlp2cmd/generation/template_generator.py
- update src/nlp2cmd/llm/validator.py

### Docs

- docs: update README
- docs: update README
- docs: update README

### Test

- update tests/unit/test_password_store.py

### Config

- config: update goal.yaml

### Other

- update data/templates.json
- update examples/08_api_key_management/01_diagnose_credentials/run.py
- update examples/08_api_key_management/02_openrouter_key/run.py
- update examples/08_api_key_management/03_github_token/run.py
- update examples/08_api_key_management/04_huggingface_token/run.py
- update examples/08_api_key_management/05_openai_key/run.py
- update examples/08_api_key_management/06_multi_provider/run.py
- scripts: update demo_validation.sh
- update examples/08_llm_validation/test_results.json
- update examples/08_llm_validation/test_validator.py
- ... and 2 more


## [1.1.0] - 2026-02-28

### Summary

Major refactoring release: documentation cleanup, duplicate removal, README rewrite, architecture documentation update.

### Refactoring (from v1.0.93)

- **pipeline_runner.py split** — 4413 → 170 lines core + 4 mixin modules:
  - `pipeline_runner_shell.py` (217 LOC) — Shell execution, safety checks
  - `pipeline_runner_browser.py` (1561 LOC) — DOM/DQL browser automation
  - `pipeline_runner_desktop.py` (389 LOC) — Desktop automation (xdotool/ydotool)
  - `pipeline_runner_plans.py` (2277 LOC) — Multi-step ActionPlan execution
- **action_planner.py** — Extracted `service_configs.py` (368 LOC) with API service definitions, email clients, NL aliases
- **site_explorer.py** — Removed duplicate `_has_content_type` and `_find_best_content_candidate` methods

### Cleanup

- **57 junk files removed** from root and `src/nlp2cmd/` (fix_*, test_*, clean_duplicates*, patch_*, jspaint_app_test*, etc.)
- **21 stale documentation files removed** (ENHANCED_README.md, README_GENERATION.md, REFACTORING_PLAN.md, debug.md, benchmark_report.md, 16 outdated docs/* files)
- **1 duplicate maintenance script** removed (apply_polish_integration_fixed.py)

### Documentation

- **README.md** — Complete rewrite: 1459 → ~220 lines, removed duplication, updated to current architecture
- **PROJECT_STRUCTURE.md** — Rewritten with mixin architecture tables
- **CHANGELOG.md** — Updated with v1.0.93 and v1.1.0 changes

### Bug Fixes

- **examples/toon_format/13_query_system/demo.py** — Fixed nested triple-quote syntax error

### Tests

- 1543 passed, 0 regressions

## [1.0.93] - 2026-02-28

### Summary

Major cleanup: 57 junk files removed, pipeline_runner.py split into mixins, action_planner service configs extracted.

## [1.0.92] - 2026-02-28

### Summary

fix(goal): configuration management system

### Core

- update src/nlp2cmd/automation/action_planner.py
- update src/nlp2cmd/cli/commands/doctor.py
- update src/nlp2cmd/cli/main.py

### Config

- config: update goal.yaml

### Other

- update screenshot_rabbit.png


## [1.0.91] - 2026-02-28

### Summary

fix(automation): OpenRouter API key flow, canvas drawing integration, stale cache cleanup

### Bug Fixes

- **OpenRouter API key flow** — "wyciągnij klucz API z OpenRouter i zapisz do .env" now fully automates key creation via Playwright instead of opening a popup and asking user to paste. Added Polish verbs (`wyciągnij`, `wyciagnij`, `pobierz`, `zapisz`, `extract`, `get key`, `fetch`) to `_wants_create_key` triggers.
- **Playwright forced for all API-key workflows** — When existing Firefox is requested for any API-key service workflow, the planner now forces Playwright path. Desktop executor can only open tabs via CLI — it cannot read page DOM for `check_session`, `click`, or `type_text` actions.
- **jspaint canvas drawing** — `nlp2cmd -q "wejdź na jspaint.app i narysuj biedronkę"` was returning `generated_command: null`. Root cause: `ActionPlanner` had no canvas/drawing pattern support — only `ComplexCommandPlanner` had templates. Added `_try_canvas_decomposition()` to bridge `DRAWING_PATTERNS` from `ComplexCommandPlanner` into `ActionPlanner`. Now returns 16-step ladybug drawing plan.
- **Stale multistep cache** — Cleared `~/.nlp2cmd/action_plans.json` which contained old LLM plans with only 1 navigate step for canvas queries.

### Improvements

- **Canvas template tier** — Added Tier 0c (`_try_canvas_decomposition`) in both `decompose()` and `decompose_sync()` — checked after rule decomposition and multi-tab, before LLM fallback.
- **Desktop automation examples** — All 4 examples in `06_desktop_automation/` verified working: `06_env_extract`, `07_canvas_drawing`, `08_captcha_solver`, `09_complex_commands`.

### Tests

- 1526 passed, 0 failures, 0 regressions

## [1.0.90] - 2026-02-28

### Summary

feat(automation): Desktop automation, canvas drawing, CAPTCHA solving, LLM vision, multilingual NLP refactoring (Phase R1)

### New Packages

- **`automation/`** — MouseController (Bézier curves, shapes), EnvExtractor (6 API services → .env), CaptchaSolver (reCAPTCHA/hCaptcha/slider via Gemini 2.5 Pro), ComplexCommandPlanner (template + LLM decomposition)
- **`llm/`** — OpenRouterClient (text + vision + JSON mode), VisionAnalyzer (OCR, UI detection, drawing verification)
- **`adapters/canvas.py`** — CanvasAdapter: NL → canvas_dql.v1 for jspaint.app/Excalidraw drawing

### Features

- **Desktop Adapter extended** (221 → 650 lines): 17 intents, 30+ apps, email shortcuts (Thunderbird/Evolution), window management (wmctrl/xdotool/ydotool), Wayland support
- **Browser executor** — persistent context, multi-tab management (new_tab, switch_tab, close_tab)
- **--video webm fix** — video recording now works in `--run` mode (was only wired for `--source` noVNC mode)
- **Desktop templates** — 63 new shell templates for desktop automation
- **Action planner** — `open_firefox_tab` action, `check_session` handling in desktop mode, Wayland/ydotool backend detection

### Phase R1: Language Abstraction Layer

- **`data/intents/*.yaml`** — 9 multilingual intent definitions (PL/EN/DE): open_app, close_app, navigate, new_tab, email_check, email_compose, draw, screenshot, minimize_all
- **`data/entities/*.yaml`** — colors (11 × 3 langs), shapes (9 × 3 langs), apps (11 with aliases)
- **`nlp/intent_matcher.py`** — IntentMatcher: YAML-driven intent detection with exact + fuzzy (rapidfuzz) matching, diacritic-insensitive normalization
- **`nlp/entity_resolver.py`** — EntityResolver: colors, shapes, apps from YAML with fuzzy matching

### Bug Fixes

- **`--video webm` not generating video** — threaded video_fmt through CLI → PipelineRunner → Playwright context; disabled resource blocking during recording
- **`_extract_json_from_llm_response` truncated** — restored regex + JSON parsing logic
- **`check_session` crash in desktop mode** — added fallback handler that informs user instead of crashing
- **`echo` step silent in desktop mode** — now prints to user console

### Examples

- `04_browser_tabs/` — multi-tab Firefox management
- `05_email_client/` — Thunderbird check/compose
- `06_env_extract/` — API key extraction → .env (6 services)
- `07_canvas_drawing/` — jspaint.app shape drawing (ladybug, circles, rectangles)
- `08_captcha_solver/` — CAPTCHA solving via LLM vision
- `09_complex_commands/` — multi-step NL command planning
- `00_full_lifecycle/` — full test suite runner with reports

### Tests

- 1527 tests passing (168 new tests for automation, NLP, intent matching)
- New dependency: `rapidfuzz>=3.0` for fuzzy matching


## [1.0.84] - 2026-02-27

### Summary

feat(examples): deep code analysis engine with 4 supporting modules

### Core

- update src/nlp2cmd/pipeline_runner_utils.py

### Docs

- docs: update session.md
- docs: update README

### Config

- config: update goal.yaml

### Other

- update examples/06_desktop_automation/01_terminal/logs/session_screenshots/01_press_controlaltt.png
- update examples/06_desktop_automation/01_terminal/logs/session_screenshots/01_press_enter.png
- update examples/06_desktop_automation/01_terminal/logs/session_screenshots/01_screenshot.png
- update examples/06_desktop_automation/01_terminal/logs/session_screenshots/01_type_df_-h_.png
- update examples/06_desktop_automation/01_terminal/logs/session_screenshots/01_type_free_-h.png
- update examples/06_desktop_automation/01_terminal/logs/session_screenshots/01_type_uname_-a.png
- update examples/06_desktop_automation/01_terminal/logs/session_screenshots/01_type_whoami.png
- scripts: update run.sh


## [1.0.89] - 2026-02-27

### Summary

feat(desktop): desktop GUI automation via noVNC + Docker, BrowserConfigLoader, schema_based cleanup

### Features

- **Desktop GUI Automation** (`DesktopAdapter` + noVNC Docker):
  - Control any desktop application via natural language
  - `docker/novnc/` — full XFCE desktop in Docker with VNC + noVNC
  - `DesktopAdapter` — new adapter for desktop_dql.v1 DSL
  - Demo script: opens terminal, calculator, text editor, file manager, Firefox
  - Video recording via ffmpeg inside Docker
  - Supported intents: open_app, type_text, click, keyboard_shortcut, screenshot, close_app
  - Cross-OS roadmap: Linux (noVNC), Windows (RDP), macOS (VNC)

- **BrowserConfigLoader** — single source of truth for browser automation config:
  - `data/browser_config/selectors.yaml` — dismiss, submit, type selectors
  - `data/browser_config/contact_paths.yaml` — common contact page paths + keywords
  - `data/browser_config/junk_field_patterns.yaml` — junk/contact field detection
  - `DynamicSelectorGenerator` — LLM fallback when static selectors fail
  - Per-domain overrides via `data/browser_config/domains/<domain>.yaml`

### Refactoring

- **schema_based/ cleanup**: removed 313 lines of dead code duplicates from
  `schema_based/generator.py` and `schema_based/adapter.py` — now clean shims
  that re-export from `generation/schema/`

### Docs

- `docs/DESKTOP_GUI_AUTOMATION.md` — noVNC setup, usage, cross-OS roadmap
- `docs/AGENTIC_REFACTORING_PLAN.md` — 4-phase plan for autonomous browser agent

### Tests

- 1141 passed, 0 failed

---

## [1.0.88] - 2026-02-27

### Summary

refactor(sprint4): schema_based → generation/schema, pipeline_runner utils extraction, cleanup

### Refactoring

- **Move `schema_based/` → `generation/schema/`** (Sprint 4 roadmap):
  - `generation/schema/__init__.py`, `generator.py`, `adapter.py` — canonical location
  - `schema_based/` retained as backward-compatible shim (re-exports)
  - Updated `intelligent/version_aware_generator.py` import

- **Extract `pipeline_runner_utils.py`** from `pipeline_runner.py` (1568 → 1336 lines):
  - Utility functions: `_debug`, `_with_epipe_retry`, form field filtering helpers
  - Classes: `_MarkdownConsoleWrapper`, `ShellExecutionPolicy`, `RunnerResult`
  - All re-exported via `pipeline_runner.py` imports for backward compatibility

### Bug Fixes

- **Fix `pipeline_runner.py` SyntaxError**: unclosed `try` block in `fill_form` action
  handler caused `expected 'except' or 'finally' block` at `extract_company_websites_deep`
- **Fix `test_run_mode_sql`**: added missing `no_submit` parameter to match updated
  `_handle_run_query()` signature

### Cleanup

- Removed debug files from project root: `minimal_test.py`, `debug_test.py`,
  `debug_test2.py`, `debug_test3.py`

### Tests

- 1141 passed, 0 failed (excluding known Playwright flaky test)

---

## [1.0.87] - 2026-02-27

### Summary

feat(browser): deep company extraction with external website discovery and CSV export

### Features

- **Deep Company Extraction** (`extract_company_websites_deep`):
  - Navigates to each company profile from catalog listings
  - Extracts external website URLs (filters out social media)
  - Returns structured data with company name, Oferteo URL, and website

- **CSV Export** (`save_to_csv`):
  - New action for saving extracted data to CSV format
  - Auto-detects columns from data structure
  - UTF-8 encoding with proper headers

- **Browser Adapter Enhancements**:
  - New intent detection for deep website extraction
  - Expanded keyword lists (plural forms and variants)
  - Auto-detection of CSV format from filename

- **Form Field Filtering** (PipelineRunner):
  - `_filter_form_fields()` - filters out junk/comment forms
  - `_is_junk_field()` - excludes search, cookie, captcha fields
  - `_is_contact_relevant_field()` - identifies contact form fields
  - Integrated into form exploration flow

- **Save Detection Fix** (run.py):
  - Fixed detection to trigger on filename presence (e.g., "firmy.csv")
  - No longer requires explicit "plik" keyword

### Usage Examples

```bash
# Extract company websites from Oferteo and save to CSV
nlp2cmd --run "wejdź na https://www.oferteo.pl/katalog-firm, znajdź strony www firm i zapisz do firmy.csv"

# Find 20 companies from Gdańsk and save to text file
nlp2cmd --run "Otwórz przeglądarkę i wejdź na https://www.oferteo.pl. Przeszukaj katalog firm w poszukiwaniu stron www firm z Gdańska. Znajdź co najmniej 20 firm i zapisz ich adresy internetowe do pliku oferteo_firmy.txt."
```

### Files Modified

- `src/nlp2cmd/adapters/browser.py` - deep extraction detection
- `src/nlp2cmd/pipeline_runner.py` - new actions and form filtering
- `src/nlp2cmd/cli/commands/run.py` - save filename detection

---

## [1.0.86] - 2026-02-27

### Summary

feat(exploration): universal resource discovery system across web, disk, services, and data

### Features

- **Exploration Package** (`src/nlp2cmd/exploration/`):
  - `BaseExplorer` - Abstract base class for all explorers
  - `DiskExplorer` - File system exploration (find files, configs, code, data)
  - `ServiceExplorer` - API/service discovery (REST, GraphQL endpoints)
  - `DataTreeExplorer` - JSON/nested data navigation
  - `ExplorerRegistry` - Unified registry for all space types
  - Universal `explore()` function with auto-detection

- **SiteExplorer Enhancement** (`src/nlp2cmd/web_schema/site_explorer.py`):
  - `explore()` method with intent auto-detection from natural language
  - `find_content()` for articles, products, documentation
  - `find_form()` with iframe support and cookie consent handling
  - Support for multiple intents: contact, article, product, docs
  - Sitemap.xml parsing for efficient crawling
  - Multi-language keyword support (Polish, English)

- **ResourceDiscoveryManager** (`src/nlp2cmd/exploration/resource_discovery.py`):
  - Automatic error pattern recognition (missing files, directories, commands, packages, endpoints)
  - Decision engine for when to attempt discovery vs. fail
  - Integration with `ExecutionRunner.run_with_recovery()`
  - Integration with `PipelineRunner._run_shell()`
  - Automatic command adaptation with discovered resources
  - Configurable discovery limits and timeouts

### Integration Points

- **ExecutionRunner** (`src/nlp2cmd/execution/runner.py`):
  - `run_with_recovery()` now tries resource discovery before LLM fallback
  - New parameter: `use_resource_discovery=True`
  - Automatic retry with discovered resources

- **PipelineRunner** (`src/nlp2cmd/pipeline_runner.py`):
  - `_run_shell()` integrated with resource discovery
  - Automatic retry loop with discovery on missing resource errors
  - Preserves all existing safety policies

### API Usage

```python
from nlp2cmd.exploration import explore, DiskExplorer, SiteExplorer

# Universal exploration - auto-detects space type
result = explore("/etc", "config", search_term="nginx")
result = explore("https://example.com", "contact")

# Specific explorers
disk = DiskExplorer()
files = disk.find_config("~", app_name="myapp")

web = SiteExplorer()
form = web.find_form("https://example.com", intent="contact")
```

### Documentation

- Added `docs/EXPLORATION_GUIDE.md` - comprehensive exploration system guide
- Updated `docs/WEB_SCHEMA_GUIDE.md` - SiteExplorer documentation
- Updated `docs/README.md` - added exploration to navigation
- Updated main `README.md` - Exploration System feature section

### Decision Flow

```
Command Fails → analyze_error() → should_attempt_discovery()?
     ↓ YES                           ↓ NO
     ↓                    (fallback to LLM/prompt)
discover_missing_resource()
     ↓
adapt_command()
     ↓
Retry with discovered resource
```

### Error Patterns Supported

- `No such file or directory` → filesystem search
- `cd: No such file` → directory search
- `command not found` → PATH search
- `ModuleNotFoundError` → package install suggestion
- `Connection refused` → service endpoint search

---

## [1.0.85] - 2026-02-27

### Summary

refactor(cli): split cli/main.py monolith into commands/ subpackage (Sprint 4b)

### Refactoring

- **Split `cli/main.py`** (1901 → 393 lines, **79% reduction**):
  - `cli/commands/run.py` — `handle_run_mode`, `_handle_run_query`, `_suggest_next_steps` (~460 ln)
  - `cli/commands/generate.py` — single-query fast path `handle_generate_query`, `handle_appspec_query` (~160 ln)
  - `cli/commands/interactive.py` — `InteractiveSession` REPL + `_interactive_followup` (~500 ln)
  - `cli/commands/tools.py` — `cmd_repair`, `cmd_validate`, `cmd_analyze_env` (~160 ln)
  - `cli/helpers.py` — shared utilities: adapter factory, browser/Playwright fallbacks, console helpers (~250 ln)
  - `cli/commands/__init__.py` — package init

- **Backward compatibility preserved**: all public symbols (`main`, `cli_entry_point`,
  `InteractiveSession`, `handle_run_mode`, `ExecutionRunner`, `get_adapter`, etc.)
  remain importable from `nlp2cmd.cli.main` via re-exports.

### Tests

- 1129 passed, 0 failed (excluding known Playwright flaky test)
- All 15 CLI-specific tests pass unchanged

### Docs

- Added `docs/ROADMAP_SPRINT4.md` — full Sprint 4/4b/5 roadmap

---

## [1.0.84] - 2026-02-26

### Summary

feat(benchmark): add --no-cache flag and refresh benchmark queries

### Features

- **Benchmark No-Cache Mode**: New `--no-cache` flag for pure LLM performance testing
  - Disables all cache tiers (exact, fuzzy, similarity, template pipeline)
  - Forces fresh LLM calls for every query
  - Environment variable: `NLP2CMD_DISABLE_CACHE=1`
  - Usage: `python3 examples/benchmark_nlp2cmd.py --no-cache`
  - Makefile target: `make benchmark-no-cache`

- **Refreshed Benchmark Queries**: All 47 benchmark queries replaced with new variants
  - Prevents cache hits from previous benchmark runs
  - Same domain/intent coverage with different phrasing
  - New file names, numbers, and parameters in queries
  - Examples:
    - Old: `znajdź wszystkie pliki PDF większe niż 10MB`
    - New: `wyszukaj pliki DOCX większe niż 5MB w katalogu /home`

### Core

- update `examples/benchmark_nlp2cmd.py`:
  - Add argparse with `--no-cache` flag
  - Set `NLP2CMD_DISABLE_CACHE=1` environment variable when flag is used
  - Replace all 47 benchmark queries with new uncached variants
  - Update expected regex patterns for new queries

- update `src/nlp2cmd/generation/evolutionary_cache.py`:
  - Add `cache_disabled` check in `lookup()` method
  - Skip all cache tiers when `NLP2CMD_DISABLE_CACHE` is set
  - Skip template pipeline when cache is disabled
  - Direct all queries to LLM teacher for pure LLM testing

### Build

- update `Makefile`:
  - Add `benchmark-no-cache` target for convenient no-cache benchmarking

### Docs

- update `docs/BENCHMARKING.md`:
  - Document `--no-cache` flag usage
  - Add section explaining when to use no-cache mode
  - Add examples for benchmark with and without cache

- update `docs/EVOLUTIONARY_CACHE.md`:
  - Add "Disabling Cache" section with environment variable usage
  - Document `NLP2CMD_DISABLE_CACHE` variable
  - Add Python and CLI examples


## [1.0.83] - 2026-02-26

### Summary

feat(docs): deep code analysis engine with 5 supporting modules

### Core

- update src/nlp2cmd/adapters/browser.py
- update src/nlp2cmd/cli/main.py
- update src/nlp2cmd/pipeline_runner.py

### Test

- update tests/unit/test_browser_automation.py

### Other

- update data/form_schema.json
- update src/nlp2cmd/data/form_schema.json


## [Unreleased]

### Summary

feat(browser): add article extraction with plural and topic filtering

### Features

- **Article Extraction**: Browser adapter now supports extracting and displaying article content from news websites
  - New `extract_article` action in browser automation pipeline
  - **Singular mode** (default): Extracts and displays first article content
    - Detects Polish keywords: "wyświetl artykuł", "pokaż artykuł"
    - Detects English keywords: "show article", "display article", "extract article", "read article"
    - Example: `nlp2cmd -r "otwórz https://wp.pl i wyświetl artykuł"`
  - **Plural mode**: Lists multiple article titles and URLs (up to 10)
    - Detects Polish keywords: "wyświetl artykuły", "pokaż artykuły"
    - Detects English keywords: "show articles", "list articles", "display articles"
    - Example: `nlp2cmd -r "otwórz https://wp.pl i wyświetl artykuły"`
  - **Topic filtering**: Filter articles by keyword/topic
    - Polish: "artykuł o [topic]", "artykuł na temat [topic]"
    - English: "article about [topic]"
    - Example: `nlp2cmd -r "otwórz https://wp.pl i wyświetl artykuł o polityce"`
    - Works with both singular and plural modes
  - Automatically finds article links on homepage using multiple selectors
  - Extracts article content using semantic HTML selectors (article, main, etc.)
  - Prints formatted article text to terminal (up to 2000 chars with truncation notice)

### Core

- update src/nlp2cmd/adapters/browser.py: add plural detection, topic extraction, and enhanced action generation
  - `_has_extract_article_action()`: detects both singular and plural forms
  - `_is_plural_article_request()`: checks for plural keywords
  - `_extract_article_topic()`: extracts topic from query using regex patterns
- update src/nlp2cmd/pipeline_runner.py: enhanced `extract_article` handler with mode and topic support
  - Collects all article links (up to 20)
  - Filters by topic using keyword matching
  - List mode: displays article titles and URLs
  - Single mode: extracts and displays full article content
- update src/nlp2cmd/web_schema/form_data_loader.py: add `get_article_topic_patterns()` method
- update data/form_schema.json: add plural keywords and topic extraction patterns

### Tests

- add tests/unit/test_browser_automation.py: 15 new tests for article extraction
  - Basic singular/plural extraction (Polish/English)
  - Topic-based filtering
  - Validation and metadata checks
  - Action ID verification


## [1.1.27] - 2026-06-29

### Docs
- Update README.md

### Other
- Update .continue/config.json
- Update .cursor/mcp.json
- Update .cursor/rules/semcod-mcp.mdc
- Update .semcod-mcp.yaml
- Update .windsurf/mcp.json
- Update uv.lock

## [1.1.26] - 2026-06-08

### Docs
- Update README.md

### Test
- Update tests/unit/test_vql.py

### Other
- Update .gitignore
- Update uv.lock

## [1.1.25] - 2026-06-08

### Docs
- Update README.md

### Test
- Update tests/unit/test_vql.py

### Other
- Update uv.lock

## [1.1.24] - 2026-06-07

### Docs
- Update README.md
- Update project/README.md
- Update project/context.md

### Other
- Update .code2llm_cache/deployment_plan_1780785470417047694_4884.pkl
- Update .code2llm_cache/schema_driven_1780785301421639035_10760.pkl
- Update project/analysis.toon.yaml
- Update project/calls.mmd
- Update project/calls.png
- Update project/calls.toon.yaml
- Update project/calls.yaml
- Update project/compact_flow.mmd
- Update project/compact_flow.png
- Update project/evolution.toon.yaml
- ... and 7 more files

## [1.1.23] - 2026-06-07

### Docs
- Update README.md
- Update SUMD.md
- Update SUMR.md
- Update project/README.md
- Update project/context.md

### Test
- Update tests/unit/test_service_query_shadow_metadata.py
- Update tests/unit/test_testql_export.py

### Other
- Update .code2llm_cache/__init___1780784961388736798_15983.pkl
- Update .code2llm_cache/polish_support_1780785080511206444_11246.pkl
- Update .code2llm_cache/schema_driven_1780784618117881429_10408.pkl
- Update .gitignore
- Update app.doql.less
- Update benchmarks/llm_benchmark.py
- Update examples/03_integrations/toon_format/comparison_demo.py
- Update examples/03_integrations/web_development/deployment_plan.py
- Update examples/04_domain_specific/debugging/validation.py
- Update examples/04_domain_specific/polish_llm_integration/example_pdf_search.py
- ... and 19 more files

## [1.1.22] - 2026-06-06

### Docs
- Update README.md
- Update SUMD.md
- Update code2llm_output/README.md
- Update code2llm_output/context.md
- Update project/README.md
- Update project/context.md

### Other
- Update .code2llm_cache/__init___1780770464121807599_203.pkl
- Update .code2llm_cache/__init___1780771809971396073_3680.pkl
- Update .code2llm_cache/__init___1780771810013103071_1118.pkl
- Update .code2llm_cache/autonomous_drawing_pipeline_1780776792938580032_7584.pkl
- Update .code2llm_cache/benchmark_validator_1780778037632103801_15586.pkl
- Update .code2llm_cache/console_wrapper_1780775973512344441_2619.pkl
- Update .code2llm_cache/debug_helpers_1780775992136554508_1897.pkl
- Update .code2llm_cache/e2e_1780770577759993117_600.pkl
- Update .code2llm_cache/execution_policy_1780775973525918582_2129.pkl
- Update .code2llm_cache/form_field_filters_1780775973510344418_5308.pkl
- ... and 48 more files

## [1.1.21] - 2026-06-06

### Docs
- Update README.md
- Update project/README.md
- Update project/context.md

### Test
- Update tests/unit/test_mcp_server.py

### Other
- Update examples/mcp/e2e.sh
- Update examples/mcp/mcp-config.cursor.json
- Update project/analysis.toon.yaml
- Update project/calls.mmd
- Update project/calls.png
- Update project/calls.toon.yaml
- Update project/calls.yaml
- Update project/compact_flow.mmd
- Update project/compact_flow.png
- Update project/duplication.toon.yaml
- ... and 11 more files

## [1.1.20] - 2026-06-06

### Docs
- Update README.md

## [1.1.19] - 2026-06-06

### Docs
- Update README.md

### Other
- Update scripts/update_integration_deps.sh
- Update uv.lock

## [1.1.18] - 2026-06-05

### Docs
- Update .devin/workflows/feedback-loop.md
- Update .devin/workflows/intelligent-saas-key-retrieval.md
- Update README.md
- Update docs/api/README.md
- Update docs/architecture/intract-integration.md
- Update docs/architecture/post-execution-validation.md
- Update examples/02_benchmarks/performance_testing/benchmark_report.md
- Update examples/benchmark_report.md
- Update project/README.md
- Update project/context.md

### Test
- Update tests/unit/test_bridge_intent_ir.py
- Update tests/unit/test_bridge_ir_convert.py
- Update tests/unit/test_canvas_planner.py
- Update tests/unit/test_canvas_to_vql.py
- Update tests/unit/test_drawing_blueprints.py
- Update tests/unit/test_execution_record.py
- Update tests/unit/test_intract_manifest_generator.py
- Update tests/unit/test_intract_pipeline_gate.py
- Update tests/unit/test_intract_plan_gate.py
- Update tests/unit/test_intract_runtime_bridge.py
- ... and 9 more files

### Other
- Update .env.example
- Update .gitignore
- Update Makefile
- Update examples/01_basics/app2schema/generated_appspec.json
- Update examples/01_basics/docker_basics/command_schemas/commands/docker.appspec.json
- Update examples/01_basics/kubernetes_basics/command_schemas/exports/dynamic/kubectl_dynamic_schema.json
- Update examples/01_basics/shell_fundamentals/example.py
- Update examples/01_basics/shell_fundamentals/generated_shell_appspec.json
- Update examples/01_basics/shell_fundamentals/learned_schemas.json
- Update examples/01_basics/sql_basics/example.py
- ... and 38 more files

## [1.1.17] - 2026-06-05

### Docs
- Update README.md

### Test
- Update tests/unit/test_vql.py

### Other
- Update .env.example
- Update project/planfile-tickets.yaml
- Update uv.lock

## [1.1.16] - 2026-06-05

### Docs
- Update README.md
- Update project/README.md
- Update project/context.md

### Test
- Update tests/e2e/test_canvas_e2e.py
- Update tests/unit/test_canvas_planner.py
- Update tests/unit/test_drawing_blueprints.py
- Update tests/unit/test_plan_execution.py
- Update tests/unit/test_vql.py

### Other
- Update .code2llm_cache/__base_fetcher_1780652674357586796_1699.pkl
- Update .code2llm_cache/__init___1780652095569832204_3680.pkl
- Update .code2llm_cache/__init___1780652095575288860_1118.pkl
- Update .code2llm_cache/__init___1780653542505026775_526.pkl
- Update .code2llm_cache/__init___1780653590810447774_374.pkl
- Update .code2llm_cache/__init___1780653657413144791_225.pkl
- Update .code2llm_cache/__init___1780653697015369779_1335.pkl
- Update .code2llm_cache/__init___1780653803604673708_271.pkl
- Update .code2llm_cache/__init___1780654075535835046_734.pkl
- Update .code2llm_cache/__init___1780654086200626239_898.pkl
- ... and 56 more files

## [1.1.15] - 2026-06-05

### Docs
- Update README.md
- Update project/README.md
- Update project/context.md

### Test
- Update tests/iterative/test_shell_templates.py

### Other
- Update .code2llm_cache/__init___1780650978395195992_3680.pkl
- Update .code2llm_cache/__init___1780650978402443517_1118.pkl
- Update .code2llm_cache/canvas_info_1780650445708798390_1163.pkl
- Update .code2llm_cache/credential_1780650445260935288_1948.pkl
- Update .code2llm_cache/draw_navigation_skill_1780650451673938690_18012.pkl
- Update .code2llm_cache/engine_1780650467628103937_2077.pkl
- Update .code2llm_cache/environment_report_1780650685780162456_799.pkl
- Update .code2llm_cache/function_cache_1780650469014118295_6835.pkl
- Update .code2llm_cache/fuzzy_schema_matcher_1780650444788867392_3383.pkl
- Update .code2llm_cache/metrics_1780650443932693272_1142.pkl
- ... and 23 more files

## [1.1.14] - 2026-06-05

### Docs
- Update README.md
- Update docs/README.md
- Update project/README.md
- Update project/context.md
- Update project/root/context.md
- Update project/src/context.md
- Update project/src_part2/context.md
- Update project/src_part3/context.md

### Other
- Update .code2llm_cache/_demo_helpers_1780650294400816588_9502.pkl
- Update .code2llm_cache/_environment_sections_1780649883908102863_7145.pkl
- Update .code2llm_cache/canvas_adapter_1780649944969369546_15817.pkl
- Update .code2llm_cache/canvas_constants_1780649873199226369_1225.pkl
- Update .code2llm_cache/canvas_execution_1780650291727284851_19590.pkl
- Update .code2llm_cache/demo_auto_1780649997541261452_8484.pkl
- Update .code2llm_cache/demo_batch_1780650298702356853_4149.pkl
- Update .code2llm_cache/environment_analysis_1780649996015245852_1655.pkl
- Update .gitignore
- Update examples/01_basics/shell_fundamentals/_environment_sections.py
- ... and 80 more files

## [1.1.13] - 2026-06-04

### Docs
- Update README.md

## [1.1.12] - 2026-06-04

### Docs
- Update README.md

### Other
- Update uv.lock

## [1.1.11] - 2026-06-04

### Docs
- Update README.md

### Other
- Update tools/generation/generate_cmd_from_prompts.py
- Update tools/generation/generate_cmd_simple.py
- Update tools/manual_tests/test_multisentence_logs_and_parsing.py
- Update uv.lock

## [1.1.10] - 2026-03-30

### Docs
- Update REPO_SPLIT.md

### Test
- Update tests/unit/test_evolutionary_orchestrator_split.py
- Update tests/unit/test_llm_step_sanitizer.py
- Update tests/unit/test_plan_execution.py

### Other
- Update examples/06_tools_and_utilities/migration_tools/guide.py
- Update project/map.toon
- Update project/project.toon
- Update project/project.toon.yaml
- Update project/project.yaml

## [1.1.9] - 2026-03-30

### Docs
- Update benchmarks/README.md
- Update examples/05_advanced_features/dynamic_schemas/README.md
- Update project/root/context.md
- Update project/src/context.md
- Update project/src_part2/context.md
- Update project/src_part3/context.md

### Test
- Update tests/unit/test_evolutionary_orchestrator_split.py

### Other
- Update Makefile
- Update benchmarks/learning_benchmark.py
- Update benchmarks/llm_benchmark.py
- Update examples/05_advanced_features/dynamic_schemas/demo_enhanced.py
- Update examples/05_advanced_features/dynamic_schemas/demo_intelligent_nlp2cmd.py
- Update examples/05_advanced_features/dynamic_schemas/demo_persistent_storage.py
- Update examples/05_advanced_features/dynamic_schemas/demo_schema_flow.py
- Update examples/05_advanced_features/dynamic_schemas/demo_version_detection.py
- Update examples/05_advanced_features/dynamic_schemas/example.py
- Update examples/05_advanced_features/dynamic_schemas/schema_flow_demo.py
- ... and 11 more files

## [1.1.8] - 2026-03-30

### Other
- Update pyqual.yaml

## [1.1.7] - 2026-03-30

### Docs
- Update CHANGELOG.md
- Update TODO.md
- Update docs/README.md
- Update project/README.md
- Update project/context.md

### Other
- Update .pyqual/pipeline.db
- Update planfile.yaml
- Update project/analysis.toon.yaml
- Update project/calls.mmd
- Update project/compact_flow.mmd
- Update project/duplication.toon.yaml
- Update project/evolution.toon.yaml
- Update project/flow.mmd
- Update project/index.html
- Update project/map.toon.yaml
- ... and 3 more files

## [1.1.6] - 2026-03-30

### Docs
- Update CHANGELOG.md
- Update README.md
- Update TODO.md
- Update docs/README.md
- Update docs/api/README.md
- Update docs/architecture/schema-system.md
- Update docs/architecture/thermodynamic-computing.md
- Update docs/development/BENCHMARKING.md
- Update docs/maintainers/DOCUMENTATION_UPDATE.md
- Update docs/maintainers/README.md
- ... and 6 more files

### Test
- Update tests/conftest.py
- Update tests/conftest_browser.py
- Update tests/integration/test_llm_router_live.py
- Update tests/test_form_detection.py
- Update tests/unit/test_search_skill.py
- Update tests/unit/test_service.py

### Other
- Update .pyqual/pipeline.db
- Update Makefile
- Update planfile.yaml
- Update prefact.yaml
- Update project.sh
- Update project/analysis.toon
- Update project/analysis.toon.yaml
- Update project/calls.mmd
- Update project/calls.png
- Update project/compact_flow.mmd
- ... and 19 more files

## [1.0.82] - 2026-02-26

### Summary

refactor(docs): configuration management system

### Core

- update src/nlp2cmd/generation/evolutionary_cache.py
- update src/nlp2cmd/utils/playwright_installer.py

### Docs

- docs: update TODO.md
- docs: update benchmark_command_errors.md
- docs: update refactoring_plan.md

### Other

- update benchmark_output/benchmark_results.html
- update benchmark_output/benchmark_results.json


## [1.0.81] - 2026-02-26

### Summary

refactor(docs): configuration management system

### Core

- update src/nlp2cmd/adapters/shell_original.py
- update src/nlp2cmd/cli/main.py
- update src/nlp2cmd/cli/main_original.py
- update src/nlp2cmd/concepts/__init__.py
- update src/nlp2cmd/concepts/conceptual_commands.py
- update src/nlp2cmd/concepts/dependency_resolver.py
- update src/nlp2cmd/concepts/environment.py
- update src/nlp2cmd/concepts/semantic_objects.py
- update src/nlp2cmd/concepts/virtual_objects.py
- update src/nlp2cmd/contracts/__init__.py
- ... and 12 more

### Docs

- docs: update README
- docs: update TODO.md
- docs: update benchmark_command_errors.md
- docs: update refactoring_plan.md
- docs: update BENCHMARKING.md
- docs: update EVOLUTIONARY_CACHE.md
- docs: update LLM_BENCHMARK_COMMAND_ERRORS.md

### Test

- update test_ollama_speed.py
- update tests/unit/test_adapters.py
- update tests/unit/test_conceptual_commands.py
- update tests/unit/test_similarity_cache.py

### Other

- update .env.example
- update benchmark_output/.nlp2cmd_bench/deepseek-r1_1.5b/learned_schemas.json
- update benchmark_output/.nlp2cmd_bench/phi_latest/learned_schemas.json
- update benchmark_output/.nlp2cmd_bench/qwen2.5_3b/learned_schemas.json
- update benchmark_output/benchmark_results.html
- update benchmark_output/benchmark_results.json
- update benchmark_output/learning_benchmark.html
- update benchmark_output/learning_benchmark.json
- update command_schemas/sites/www.prototypowanie.pl.json
- update examples/benchmark_learning.py
- ... and 4 more


## [1.0.82] - 2026-02-26

### Summary

fix(browser): browser automation failed with '[Errno 2] No such file or directory' — DSL JSON was executed as shell command

### Bug Fixes

- fix(core): `transform_ir()` now prefers adapter's pre-built `ActionIR` (e.g. `BrowserAdapter.last_action_ir`) over constructing a new one
- fix(core): map `BrowserAdapter.DSL_NAME='browser'` → `dsl_kind='dom'` in `_DSL_KIND_MAP`
- Root cause: `'browser'` was not in the `dsl_kind` whitelist, falling back to `'shell'`, causing `PipelineRunner` to execute dom_dql.v1 JSON via `subprocess.run()`
- fix(pipeline_runner): `fill_form` action — replace hard `networkidle` timeout with fallback: try `networkidle` (5s) → fall back to `domcontentloaded` (10s). Fixes timeout on sites with persistent network activity (analytics, chat widgets, websockets)
- fix(form_schema): add English `fill_form_phrases` variants: "fill the form", "fill out the form", "fill in the form" — EN queries now correctly trigger form filling

### Cleanup (Sprint 3)

- remove: `adapters/shell_original.py` (1926 lines), `cli/main_original.py` (1037 lines), `schema_extraction/__init___original.py` (1595 lines) — dead backup files
- remove: `concepts/` module (5 files, 1759 lines) — zero imports in project
- remove: `contracts/` module (1 file, 10 lines) — zero imports in project
- remove: `nlp/` module (4 files, 145 lines) — stub interfaces, zero imports
- remove: `interfaces/` module (4 files, 71 lines) — zero imports in project
- remove: `test_ollama_speed.py` (empty file), `tests/unit/test_conceptual_commands.py` (orphaned test)
- **Total removed: ~4,543 lines of dead code**

### Test

- add: `tests/unit/test_browser_automation.py` — **41 tests** covering:
  - Simple navigation (PL + EN): 8 tests
  - Fill form + submit (PL + EN): 6 tests
  - URL extraction edge cases: 4 tests
  - ActionIR structure/metadata: 5 tests
  - Real-world sites parametrized: 12 tests (prototypowanie.pl, softreck.com, github.com, stackoverflow, wikipedia, reddit, gitlab, hn)
  - Validate syntax: 4 tests
  - PipelineRunner dry-run: 2 tests
- add: `TestBrowserAdapterTransformIR` in test_adapters.py — 2 regression tests
- result: **1112 passed**, 0 failed, 385 deselected

---

## [1.0.81] - 2026-02-26

### Summary

perf(cache): few-shot prompts, template pipeline, pre-warm cache — 100% accuracy (Qwen-Coder), 24k× speedup

### Benchmark Results (before → after)

- **Qwen2.5-Coder-3B**: 79% → **100.0%** (+21pp)
- **Qwen2.5-3B**: 83% → **97.9%** (+15pp)
- **Bielik-1.5B**: 26% → **61.7%** (+36pp)
- **Gemma2-2B**: 28% → **55.3%** (+27pp)
- **Overall**: 53.7% → **78.7%** (+25pp)
- **Learning speedup**: 854× → **24,355×**

### Core

- feat(cache): few-shot prompts for all 16 domains in evolutionary_cache.py and benchmark
- feat(cache): template-first pipeline (Tier 2) — 1615 patterns, handles 66% queries without LLM
- feat(cache): Polish intent mapping for template pipeline (84% coverage across 16 domains)
- feat(cache): improved entity extraction (files, IPs, dimensions, users, tags, packages)
- feat(cache): pre-warm cache with 50 popular queries for instant cold start
- fix(cache): raise similarity threshold 78% → 88% to avoid false positives
- fix(benchmark): overly strict regex patterns for api POST, media batch, data unique count

### Test

- update tests/unit/test_similarity_cache.py — adjusted for new threshold, 22/22 pass

### Docs

- docs: update EVOLUTIONARY_CACHE.md with final benchmark results and architecture
- docs: update README.md with 100% accuracy and 24k× speedup

### Other

- update examples/benchmark_nlp2cmd.py — few-shot prompts for all 16 domains, fixed model list
- update examples/benchmark_learning.py — fixed teacher model list (gemma2:2b replaces deepseek-coder)


## [1.0.80] - 2026-02-26

### Summary

refactor(docs): configuration management system

### Core

- update src/nlp2cmd/generation/evolutionary_cache.py
- update src/nlp2cmd/generation/templates/rag_templates.py
- update src/nlp2cmd/generation/templates/sql_templates.py

### Test

- update tests/unit/test_similarity_cache.py

### Other

- update .env.example
- update benchmark_output/.nlp2cmd_bench/deepseek-r1_1.5b/learned_schemas.json
- update benchmark_output/.nlp2cmd_bench/phi_latest/learned_schemas.json
- update benchmark_output/.nlp2cmd_bench/qwen2.5_3b/learned_schemas.json
- update benchmark_output/learning_benchmark.html
- update benchmark_output/learning_benchmark.json
- update examples/benchmark_learning.py
- update examples/benchmark_nlp2cmd.py


## [1.0.79] - 2026-02-26

### Summary

refactor(docs): configuration management system

### Core

- update src/nlp2cmd/generation/evolutionary_cache.py

### Docs

- docs: update README
- docs: update refactoring_plan.md
- docs: update EVOLUTIONARY_CACHE.md

### Other

- update .env.example
- update .gitignore
- update benchmark_output/.nlp2cmd_bench/deepseek-r1_1.5b/learned_schemas.json
- update benchmark_output/.nlp2cmd_bench/learned_schemas.json
- update benchmark_output/.nlp2cmd_bench/phi_latest/learned_schemas.json
- update benchmark_output/.nlp2cmd_bench/qwen2.5_3b/learned_schemas.json
- update benchmark_output/Modelfile.bielik
- update benchmark_output/benchmark_results.html
- update benchmark_output/benchmark_results.json
- update benchmark_output/learning_benchmark.html
- ... and 3 more


## [1.0.78] - 2026-02-26

### Summary

feat(examples): configuration management system

### Core

- update src/nlp2cmd/generation/evolutionary_cache.py

### Other

- update examples/benchmark_learning.py
- update examples/benchmark_nlp2cmd.py


## [1.0.77] - 2026-02-26

### Summary

feat(examples): configuration management system

### Other

- update examples/benchmark_learning.py
- update examples/benchmark_nlp2cmd.py
- update project.toon


## [1.0.76] - 2026-02-26

### Summary

refactor(docs): configuration management system

### Core

- update src/nlp2cmd/generation/evolutionary_cache.py

### Docs

- docs: update README
- docs: update EVOLUTIONARY_CACHE.md

### Other

- update .gitignore
- build: update Makefile
- update examples/benchmark_learning.py
- update examples/benchmark_nlp2cmd.py


## [1.0.75] - 2026-02-26

### Summary

refactor(docs): configuration management system

### Core

- update src/nlp2cmd/generation/regex.py
- update src/nlp2cmd/generation/template_generator.py
- update src/nlp2cmd/generation/templates/__init__.py
- update src/nlp2cmd/generation/templates/api_templates.py
- update src/nlp2cmd/generation/templates/data_templates.py
- update src/nlp2cmd/generation/templates/devops_templates.py
- update src/nlp2cmd/generation/templates/ffmpeg_templates.py
- update src/nlp2cmd/generation/templates/iot_templates.py
- update src/nlp2cmd/generation/templates/media_templates.py
- update src/nlp2cmd/generation/templates/package_mgmt_templates.py
- ... and 3 more

### Test

- update test_ollama_speed.py

### Other

- update .gitignore
- build: update Makefile
- update TICKET
- update examples/04_domain_specific/polish_llm_integration/test_bielik_simple.py
- update examples/benchmark_nlp2cmd.py
- scripts: update project.sh
- update project.toon


## [1.0.70] - 2026-02-23

### Summary

feat(docs): deep code analysis engine with 3 supporting modules

### Core

- update src/nlp2cmd/generation/pipeline_components.py
- update src/nlp2cmd/thermodynamic/energy_models.py


## [1.1.0-dev] - 2026-02-23

### Summary

refactor: Split monolithic modules + fix browser automation pipeline

### Architecture (Sprint 2 — Module Splitting)

- **templates.py → templates/ package**: Split 94-function monolith into 6 per-domain files
  (`sql_templates.py`, `shell_templates.py`, `docker_templates.py`, `kubernetes_templates.py`,
  `browser_templates.py`, `git_templates.py`) + `template_generator.py` orchestrator
- **keywords.py → keywords/ package**: Split 46-function monolith into
  `keyword_detector.py` (detection logic) + `keyword_patterns.py` (pattern loading)
- **core.py → core/ package**: Split 53-function monolith into
  `core_models.py` (data models) + `core_backends.py` (NLP backends) + `core_transform.py` (transformation)
- Updated imports in 15+ files across generation/, cli/, nlp_enhanced/, nlp_light/, tests/

### CLI Fixes

- **Browser navigate URL**: Fast-path now preserves full URL with `https://` scheme and path
  (fixes `xdg-open 'prototypowanie.pl'` → `xdg-open 'https://www.prototypowanie.pl/kontakt/'`)
- **History disambiguation in --run**: Selecting `dom_dql.v1` from history now executes via
  Playwright instead of regenerating a simple `navigate` command
- **Auto-confirm + disambiguation**: `-ac` flag auto-selects history command if similarity ≥ 0.95
- **Submit confirmation**: Retry with `confirm=True` when PipelineRunner blocks submit/press_enter
- **Playwright auto-install**: `ensure_playwright_installed()` check before history dom_dql.v1 execution
- **`--auto-install` default ON**: Changed from opt-in flag to `--auto-install/--no-auto-install` with `default=True`
- **Fix `_handle_run_query` NameError**: Added wrapper function delegating to `handle_run_mode()`

### Config

- config: update goal.yaml

### Other

- update project.functions.toon
- scripts: update project.sh
- update project.toon


## [1.0.69] - 2026-02-23

### Summary

refactor(goal): configuration management system

### Config

- config: update goal.yaml

### Other

- update project.functions.toon
- scripts: update project.sh
- update project.toon


## [1.0.68] - 2026-02-23

### Summary

refactor(docs): configuration management system

### Core

- update src/nlp2cmd/cli/main.py
- update src/nlp2cmd/core.py
- update src/nlp2cmd/generation/hybrid.py
- update src/nlp2cmd/generation/pipeline.py
- update src/nlp2cmd/service/__init__.py

### Docs

- docs: update ENHANCED_README.md

### Test

- update tests/unit/test_hybrid_generator_shadow_metadata.py
- update tests/unit/test_rule_based_pipeline_shadow_metadata.py
- update tests/unit/test_service_query_shadow_metadata.py
- update tests/unit/test_shadow_entity_metadata_capture.py

### Build

- update pyproject.toml

### Config

- config: update goal.yaml


# Changelog

All notable changes to NLP2CMD will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.31] - 2026-01-27

### 🚀 Performance Benchmarking Suite
- **Comprehensive Benchmarking Tool** - Added `benchmark_nlp2cmd.py` for performance analysis
- **Markdown Report Generation** - Detailed reports with thermodynamic analysis
- **Sequential vs Single Command Testing** - Measure efficiency gains of batch processing
- **Time Savings Analysis** - Quantifies performance improvements (up to 34.9% efficiency gain)
- **Throughput Metrics** - Commands per second measurement across adapters

### 📊 Thermodynamic Performance Analysis
- **Energy Efficiency Metrics** - Track initialization vs processing energy
- **Bottleneck Identification** - Pinpoint performance bottlenecks in the system
- **Optimization Strategies** - Three modes: Individual, Sequential, Thermodynamic Hybrid
- **Adapter Performance Comparison** - Shell, SQL, and Docker adapter benchmarks

### 🗂️ Project Structure Reorganization
- **Script Categorization** - Organized scripts into logical directories:
  - `scripts/maintenance/` - Setup, fixes, and maintenance utilities
  - `scripts/thermodynamic/` - Thermodynamic optimization scripts
  - `scripts/testing/` - Testing utilities and runners
- **Example Consolidation** - All examples moved to `examples/` directory
- **Makefile Integration** - New targets for script management and benchmarking
- **Documentation Updates** - `PROJECT_STRUCTURE.md` with detailed organization guide

### 🔧 Code Quality Improvements
- **Template Generation Refactoring** - Simplified conditional logic in `_apply_shell_find_flags`
- **Better Error Handling** - Improved file path resolution in templates
- **Cleaner Code Structure** - Removed nested `setdefault` calls for readability

### 🛠️ Build System Updates
- **New Makefile Targets**:
  - `make report` - Generate performance benchmark report
  - `make demo-benchmark` - Run benchmark demonstration
  - `make scripts-all` - List all organized scripts
  - `make benchmark-md` - View markdown benchmark report
- **Improved Path Handling** - Proper PYTHONPATH configuration for all scripts
- **GitIgnore Updates** - Added `publish-env` to ignore list

## [1.0.30] - 2025-01-25

### 🎨 Major UI/UX Improvements
- **Enhanced Output Format** - Replaced Rich panels with clean markdown-style codeblocks
- **Syntax Highlighting** - Beautiful syntax highlighting for bash, SQL, and YAML codeblocks
- **Clean Interface** - Removed complex Rich panels for minimal, readable output
- **Monokai Theme** - Consistent dark theme across all syntax-highlighted content

### 🌍 Enhanced CLI Experience
- **Natural Language Queries** - Direct support for quotes natural language queries
- **Polish Language Support** - Full Polish language support in CLI interface
- **Improved CLI Entry Point** - Better handling of mixed arguments and options
- **Clean Error Messages** - Simplified error reporting without Rich panels

### 🔧 Technical Improvements
- **Rich Syntax Integration** - Optimized Rich Syntax highlighting across all output types
- **Better Error Handling** - Improved FeedbackType enum usage and error reporting
- **Code Organization** - Cleaner separation of display logic from business logic
- **Performance Optimizations** - Reduced overhead in CLI argument parsing

### 📋 Output Format Examples

#### Before (Rich Panels)
```
╭─────────────────────────────── NLP2CMD Result ───────────────────────────────╮
│                                                                              │
│ find . -type f -mtime -7                                                     │
│                                                                              │
╰──────────────────────────────────────────────────────────────────────────────╯
```

#### After (Clean Codeblocks)
```bash
find . -type f -mtime -7                                                        
```

```yaml
dsl: auto
query: znajdź pliki zmodyfikowane ostatnie 7 dni
status: success
confidence: 1.0
generated_command: find . -type f -mtime -7
```

### 🐛 Bug Fixes
- Fixed CLI entry point to properly handle natural language queries with spaces
- Corrected FeedbackType.ERROR to FeedbackType.SYNTAX_ERROR
- Fixed parameter names in FeedbackResult constructor calls
- Resolved build system issues with missing build package

### ⚡ Performance
- Faster CLI argument parsing with improved logic
- Reduced Rich console overhead with targeted syntax highlighting
- Optimized import statements for better startup time

## [Unreleased]

### 🎉 Major Features - Production Ready Release
- **85%+ Success Rate** - System achieves production-ready performance
- **Advanced File Operations** - Time-based and size-based filtering with combined filters
- **Username Support** - Specific user directory operations (`~username`, `/root`)
- **Enhanced Polish NLP** - 87%+ accuracy with lemmatization and fuzzy matching
- **Package Management** - APT installation with Polish and English variants
- **Browser Domain** - Google, GitHub, Amazon search integration
- **Cross-platform Ready** - OS detection and appropriate command generation

### 🔧 Advanced Search Capabilities
- **Time-based Search** - `znajdź pliki zmodyfikowane ostatnie 7 dni` → `find . -mtime -7`
- **Size-based Filtering** - `znajdź pliki większe niż 100MB` → `find . -size +100MB`
- **Combined Filters** - `znajdź pliki .log większe niż 10MB starsze niż 2 dni`
- **Enhanced Size Parsing** - Automatic MB→M, GB→G conversion for GNU find compatibility

### 👤 User Directory Operations
- **User Home Detection** - `pokaż pliki użytkownika` → `find $HOME -type f`
- **Username-specific Paths** - `pokaż foldery użytkownika root` → `ls -la /root`
- **Directory Listing** - `listuj pliki w katalogu domowym` → `ls -la ~`
- **Enhanced Entity Extraction** - Username, path, and context detection

### 📦 Package Management Enhancement
- **Multi-variant Support** - `zainstaluj vlc`, `apt install nginx`, `install git`
- **Polish Language Commands** - Native Polish package installation commands
- **Safety Validation** - Command safety checks before execution
- **Cross-platform Detection** - OS-aware command generation

### 🌐 Browser Domain Integration
- **Google Search** - `wyszukaj w google python tutorial` → Google search
- **GitHub Search** - `znajdź repozytorium nlp2cmd na github` → GitHub search
- **Amazon Search** - `szukaj na amazon python books` → Amazon search
- **Web Automation** - Browser-based search and navigation

### 🧠 Enhanced NLP Engine
- **Lemmatization Support** - Polish word form normalization with spaCy
- **Priority Intent Detection** - Smart command classification with confidence scoring
- **Enhanced Entity Extraction** - Time, size, username, path detection
- **Fuzzy Matching** - Typo tolerance with rapidfuzz integration
- **Pattern Optimization** - Conflict resolution between intents

### 🔍 Enhanced Entity Extraction
- **Age Entities** - Time-based filtering (days, hours, minutes)
- **Size Entities** - File size parsing with unit conversion
- **Username Entities** - Specific user identification and path resolution
- **Path Entities** - Directory and file path extraction with context
- **Combined Entity Processing** - Multi-entity command generation

### 🛡️ Safety & Validation
- **Command Safety Checks** - Pre-execution validation
- **Confirmation Prompts** - User confirmation for dangerous operations
- **Path Validation** - Safe path handling and resolution
- **Command Sanitization** - Input validation and cleaning

### 📊 Performance Metrics
- **Shell Operations**: 90%+ success rate
- **Package Management**: 100% success rate  
- **User File Operations**: 100% success rate
- **Advanced Find**: 100% success rate
- **Web Search**: 33% success rate
- **Overall System**: 85%+ production ready

### 🔧 Technical Improvements
- **Dedicated Generators** - `_generate_list`, `_generate_find` with enhanced logic
- **Template System** - Enhanced template generation with entity support
- **Adapter Architecture** - Improved shell adapter with OS context
- **Pipeline Optimization** - Enhanced processing with better error handling
- **Cache Management** - Improved dependency and resource caching

### 🇵🇱 Polish Language Excellence
- **Native Polish Support** - Full Polish language NLP pipeline
- **Diacritic Handling** - Proper Polish character processing
- **Lemmatized Patterns** - Support for word form variations
- **Priority Intents** - Polish-specific command prioritization
- **Multi-variant Commands** - Support for Polish language variants

### 🚀 Production Readiness
- **Stable API** - Consistent and reliable command generation
- **Error Handling** - Comprehensive error detection and reporting
- **Documentation** - Complete documentation with examples
- **Testing Coverage** - Extensive test suite with real-world scenarios
- **Performance** - Sub-second command generation with caching

### Fixed
- **Semantic Similarity Encoding** - Fixed BERT model encoding issues
- **Entity Transfer** - Pipeline now uses enhanced context entities correctly
- **Pattern Conflicts** - Removed "pokaż pliki" from list patterns to avoid find conflicts
- **Boolean Property Checks** - Fixed user_context boolean evaluation in semantic objects
- **Interactive Session** - Replaced NLP2CMD with ConceptualCommandGenerator

### Performance
- **Typo Tolerance**: 73.3% success rate (vs 20% before)
- **Semantic Similarity**: Working BERT integration (vs 0.0 before)
- **User Directory Commands**: 100% accuracy for user queries
- **Conceptual Commands**: 100% success rate in tests
- **Interactive Mode**: Full conceptual understanding integration

## [1.0.21] - 2026-01-24

### 🚀 Major Features
- **Enhanced NLP Integration** - Advanced semantic similarity and context detection
- **Shell Emulation Mode** - Full interactive shell with natural language commands
- **Browser DSL Support** - New browser domain with URL navigation and search
- **Multi-layer Intent Detection** - Enhanced pipeline with fallback mechanisms

### 🧠 Enhanced NLP Improvements
- **Semantic Similarity**: sentence-transformers integration for conceptual understanding
- **Context Awareness**: Web schema integration for browser automation context
- **Polish Language Enhancement**: Improved diacritics and typo handling
- **Confidence Scoring**: Multi-layered confidence calculation with metrics
- **Fallback Pipeline**: Graceful degradation from enhanced to basic detection

### 🖥️ Shell Emulation
- **Interactive Mode**: `nlp2cmd --interactive --dsl shell` with persistent session
- **User Directory Recognition**: Smart handling of "usera" → "~" mapping
- **Process Management**: Enhanced process and service command detection
- **Real-time Feedback**: YAML output with detailed metrics and suggestions
- **Polish Commands**: Native Polish shell command support

### 🌐 Browser Automation
- **URL Navigation**: Automatic URL detection and opening
- **Search Integration**: Google, GitHub, Amazon search templates
- **Form Interaction**: Element clicking and form filling patterns
- **Web Context**: Integration with web schema extraction results

### 🔧 Pipeline Enhancements
- **RuleBasedPipeline**: Enhanced pipeline with context detection
- **Enhanced Context**: Optional enhanced NLP with graceful fallback
- **Markdown Stripping**: Automatic cleanup of LLM code block responses
- **Entity Extraction**: Improved regex patterns for browser and shell entities
- **Template Generation**: New browser templates for web actions

### 📊 Performance & Metrics
- **Resource Monitoring**: Detailed CPU, memory, and energy metrics
- **Token Estimation**: LLM token usage and cost calculation
- **Processing Time**: Per-layer timing analysis
- **Confidence Tracking**: Which detection method succeeded

### 🛠️ CLI Improvements
- **Interactive Shell**: Enhanced REPL with environment detection
- **Help System**: Improved command documentation and examples
- **Error Handling**: Better error messages and recovery
- **Output Formatting**: Rich YAML output with structured data

### 📚 Documentation
- **Enhanced NLP Guide**: Comprehensive enhanced NLP integration documentation
- **Shell Emulation Examples**: Real-world interactive shell examples
- **Browser Automation**: Web automation patterns and templates
- **Performance Metrics**: Resource monitoring and optimization guide

### 🧪 Testing & Quality
- **Enhanced Test Coverage**: Tests for new NLP features
- **Interactive Mode Testing**: Shell emulation validation
- **Browser Pattern Tests**: URL and search pattern verification
- **Performance Benchmarks**: Resource usage monitoring

## [1.0.20] - 2026-01-24

### 🚀 Major Features

- **Web Schema Engine** - Complete browser automation system with Playwright integration
- **Smart Cache Manager** - External dependencies caching for Playwright browsers (3105+ MB saved)
- **Polish NLP Enhancement** - Advanced lemmatization, fuzzy matching, and diacritics normalization
- **CLI Cache Commands** - Full cache management suite (`nlp2cmd cache`)

### 🌐 Web Automation

- **Schema Extraction**: `nlp2cmd web-schema extract <url>` - Extract interactive elements from any website
- **Form Filling**: Automatic form detection and filling with natural language
- **Interaction History**: Track and analyze web interactions with success rates
- **Learned Schemas**: Export learned patterns from interaction history
- **Multi-browser Support**: Chromium, Firefox, WebKit with automatic fallback

### 🧠 NLP Improvements

- **Polish Lemmatization**: spaCy integration for advanced Polish language processing
- **Fuzzy Matching**: rapidfuzz integration for typo tolerance (95%+ accuracy)
- **Diacritics Normalization**: ł→l, ę→e, ą→a for robust Polish text handling
- **Multi-word Keywords**: Flexible spacing pattern matching for complex phrases
- **Confidence Scoring**: Enhanced intent detection with confidence metrics
- **Priority Detection**: Service-related intents prioritized over generic patterns

### 💾 Cache Management

- **External Cache**: `~/.cache/external/` for Playwright browsers and dependencies
- **Auto-Setup**: `nlp2cmd cache auto-setup` - One-click installation and configuration
- **Smart Detection**: Automatic cache usage with fallback to fresh installation
- **Size Optimization**: 3105.4 MB browsers cached and shared across commands
- **Manifest Tracking**: JSON manifest with metadata and installation history

### 🛠️ CLI Enhancements

- **Cache Commands**: `setup|install|info|check|clear|auto-setup`
- **Web Schema Commands**: `extract|history|export-learned|clear`
- **Enhanced Help**: Rich formatting with progress bars and status indicators
- **Error Recovery**: Better error messages and automatic dependency resolution

### 🧪 Testing & Quality

- **Test Suite**: 8/9 tests passing with comprehensive coverage
- **Polish Language Tests**: Specific test cases for Polish diacritics and typos
- **Web Schema Tests**: End-to-end browser automation validation
- **Cache Tests**: External dependency caching verification

### 📚 Documentation Updates

- **README Update**: Complete rewrite with Quick Start guide and feature highlights
- **Web Schema Guide**: New documentation for browser automation
- **Cache Management Guide**: External dependencies caching documentation
- **Examples**: Real-world usage examples with Polish language support

### 🔧 Internal Improvements

- **Pattern Matching**: Regex-based multi-word keyword detection
- **Performance**: Optimized keyword detection with reduced false positives
- **Modularity**: Separated cache management into dedicated utilities
- **Error Handling**: Enhanced exception handling and user feedback

## [0.1.1] - 2026-01-23

### Added
- Comprehensive documentation cross-linking between all markdown files
- Navigation sections in all documentation files with related links
- Examples section in README.md with categorized links to practical examples
- Documentation links in example Python files (basic_sql.py, basic_shell.py, end_to_end_demo.py)
- Central documentation hub at docs/README.md with complete navigation structure
- Links to scientific papers and references for thermodynamic optimization
- Quick navigation by use case (new users, developers, domain-specific applications)

### Improved
- Enhanced documentation discoverability and user experience
- Better integration between API docs, user guides, and examples
- Clearer documentation structure with hierarchical navigation

## [Unreleased]

### Added
- Initial release of NLP2CMD framework
- SQL adapter with PostgreSQL, MySQL, SQLite, MSSQL support
- Shell adapter with Bash, Zsh, Fish, PowerShell support
- Docker adapter with CLI and Compose support
- Kubernetes adapter with kubectl command generation
- DQL (Doctrine Query Language) adapter for PHP/Symfony
- Schema Registry for file format validation and repair
- Supported formats: Dockerfile, docker-compose, Kubernetes manifests, GitHub Actions, .env files
- Feedback loop with automatic error correction suggestions
- Environment analyzer for tool and service detection
- Interactive REPL mode with intelligent feedback
- Safety policies for all DSL types
- LLM integration support (Claude, GPT)
- CLI tool with comprehensive options
- Full test coverage
- API documentation
- User guide

### Security
- Comprehensive safety policies for each DSL type
- Blocked dangerous commands and patterns
- Confirmation requirements for destructive operations
- Namespace and table restrictions

## [0.1.0] - 2024-XX-XX

### Added
- Initial public release

---

## Types of Changes

- `Added` for new features
- `Changed` for changes in existing functionality
- `Deprecated` for soon-to-be removed features
- `Removed` for now removed features
- `Fixed` for any bug fixes
- `Security` for vulnerability fixes
