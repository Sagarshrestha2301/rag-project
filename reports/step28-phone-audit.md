# Step 28 phone audit (headless Chrome, served bytes)

Server: http://127.0.0.1:8300. Chrome viewports, device scale 1, fresh localStorage before each width.

| viewport | shell | h-scroll | header overflow | sidebar at first load | composer above fold | input | controls < 44px | overlay open/close |
|---|---|---|---|---|---|---|---|---|
| phone-360x740 | fills | no | no | hidden | yes | 16px | - | PASS |
| phone-360-landscape | fills | no | no | hidden | yes | 16px | - | PASS |
| phone-390x844 | fills | no | no | hidden | yes | 16px | - | PASS |
| phone-430x932 | fills | no | no | hidden | yes | 16px | - | PASS |
| phone-430-landscape | &mdash; | no | no | shown | yes | 16px | Hide sidebar 20x26; + New chat 239x39; New chat× 239x37; × 17x19; Switch theme 24x25; Evidence 71x28; Save chat 74x28; Send 34x34 | - |
| tablet-768x1024 | fills | no | no | hidden | yes | 16px | - | PASS |
| laptop-1024x768 | &mdash; | no | no | shown | yes | 16px | Hide sidebar 20x26; + New chat 239x39; New chat× 239x37; × 17x19; Switch theme 24x25; Evidence 71x28; Save chat 74x28; Send 34x34 | - |
| desktop-1440x900 | &mdash; | no | no | shown | yes | 16px | Hide sidebar 20x26; + New chat 239x39; New chat× 239x37; × 17x19; Switch theme 24x25; Evidence 71x28; Save chat 74x28; Send 34x34 | - |

**0 of 5 phone viewports have a problem.**
