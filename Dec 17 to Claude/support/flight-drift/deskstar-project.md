# Open the MH370 remote project

The Mac's existing OpenSSH alias is deskstar (pete, port 2222). The supplied Tailscale IPv4 address is <deskstar-address>. Once the Mac’s Tailscale app can ping deskstar, verify the existing SSH service from ordinary Mac Terminal with `ssh -o ConnectTimeout=8 -o HostName=<deskstar-address> deskstar hostname`. If this returns the deskstar hostname and the short name still fails, set `HostName <deskstar-address>` inside the existing deskstar entry in `~/.ssh/config`, retaining the existing user, port and key. Then check `ssh deskstar hostname`. The saved alias is what the desktop app will use. Check `codex --version` and `codex login status` in the remote account. The remote login shell needs to be able to find Codex on its PATH. For a headless computer, OpenAI supports `codex login --device-auth`. This requires device-code login to be enabled on the account.

In the Mac's ChatGPT desktop app open Settings → Connections → SSH, enable deskstar, and save /home/pete/mh370 as a remote project. Start a chat in that remote project. To verify it is reading the correct copy, list drift/coef/runs/augB-globcurrent-[1-8] and drift/coef/runs/augB-glorys12-[1-8] from the project root.

The 16 production transport legs are reported finished. With the remote project open, first check whether someone has already scored them since 11 December. If necessary the analysis package includes analysis/expanded_score.py. The script uses the original 35-item selection, recovery delay and background. It checks that the 140 old node scores reproduce the archived CSV before the complete expanded table can be released. From the extracted package directory on deskstar, one possible project command is:

    OPENBLAS_NUM_THREADS=1 ~/venv-arr/bin/python analysis/expanded_score.py --work ~/mh370/drift/coef/analysis-dec16 --reference original-records/native-drift35-node-log-likelihoods.csv

The 35-item script needs the original all39-d20 scoring coefficients and the native bin-rescore executable from the existing deskstar project. The conditional RNZAF factor is a separate reweighting using the paired flaperon trajectories (see README), not an automatic output of this score.

Official OpenAI guidance:
- https://learn.chatgpt.com/docs/remote-connections#connect-to-an-ssh-host
- https://learn.chatgpt.com/docs/auth#login-on-headless-devices
- https://learn.chatgpt.com/docs/enterprise/chatgpt-work-overview
