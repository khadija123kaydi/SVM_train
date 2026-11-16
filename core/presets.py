from core.config import FEATURES

_DEFAULT = dict(
    duration=0, protocol_type="tcp", service="http", flag="SF",
    src_bytes=232, dst_bytes=8153, land=0, wrong_fragment=0, urgent=0,
    hot=0, num_failed_logins=0, logged_in=1, num_compromised=0,
    root_shell=0, su_attempted=0, num_root=0, num_file_creations=0,
    num_shells=0, num_access_files=0, num_outbound_cmds=0,
    is_host_login=0, is_guest_login=0, count=5, srv_count=5,
    serror_rate=0.0, srv_serror_rate=0.0, rerror_rate=0.0, srv_rerror_rate=0.0,
    same_srv_rate=1.0, diff_srv_rate=0.0, srv_diff_host_rate=0.0,
    dst_host_count=30, dst_host_srv_count=255, dst_host_same_srv_rate=1.0,
    dst_host_diff_srv_rate=0.0, dst_host_same_src_port_rate=0.03,
    dst_host_srv_diff_host_rate=0.04, dst_host_serror_rate=0.03,
    dst_host_srv_serror_rate=0.01, dst_host_rerror_rate=0.0,
    dst_host_srv_rerror_rate=0.01,
)
DEFAULT_RECORD = {k: _DEFAULT[k] for k in FEATURES}   # fixes the column order

SCENARIOS = {
    "Normal web browsing": dict(
        label="normal", expected="Normal",
        description="Short HTTP session with a normal volume of data in both directions.",
        fields={}),
    "SYN flood (DoS – neptune)": dict(
        label="neptune", expected="Attack",
        description="Many half-open TCP connections (flag S0) to the same host in a short window.",
        fields=dict(service="private", flag="S0", src_bytes=0, dst_bytes=0, logged_in=0,
                    count=123, srv_count=6, serror_rate=1.0, srv_serror_rate=1.0,
                    same_srv_rate=0.05, diff_srv_rate=0.07, dst_host_count=255,
                    dst_host_srv_count=26, dst_host_same_srv_rate=0.1,
                    dst_host_diff_srv_rate=0.05, dst_host_same_src_port_rate=0.0,
                    dst_host_srv_diff_host_rate=0.0, dst_host_serror_rate=1.0,
                    dst_host_srv_serror_rate=1.0, dst_host_srv_rerror_rate=0.0)),
    "ICMP flood (DoS – smurf)": dict(
        label="smurf", expected="Attack",
        description="Flood of ICMP echo replies, about 500 connections in the 2-second window.",
        fields=dict(protocol_type="icmp", service="ecr_i", src_bytes=1032, dst_bytes=0,
                    logged_in=0, count=511, srv_count=511, same_srv_rate=1.0,
                    dst_host_count=255, dst_host_srv_count=255,
                    dst_host_same_srv_rate=1.0, dst_host_same_src_port_rate=1.0,
                    dst_host_srv_diff_host_rate=0.0, dst_host_serror_rate=0.0,
                    dst_host_srv_serror_rate=0.0, dst_host_srv_rerror_rate=0.0)),
    "Port scan (Probe)": dict(
        label="portsweep", expected="Attack",
        description="Many rejected connections (flag REJ) probing different services.",
        fields=dict(service="private", flag="REJ", src_bytes=0, dst_bytes=0, logged_in=0,
                    count=150, srv_count=10, rerror_rate=1.0, srv_rerror_rate=1.0,
                    same_srv_rate=0.07, diff_srv_rate=0.06, dst_host_count=255,
                    dst_host_srv_count=10, dst_host_same_srv_rate=0.04,
                    dst_host_diff_srv_rate=0.06, dst_host_same_src_port_rate=0.0,
                    dst_host_srv_diff_host_rate=0.0, dst_host_serror_rate=0.0,
                    dst_host_srv_serror_rate=0.0, dst_host_rerror_rate=1.0,
                    dst_host_srv_rerror_rate=1.0)),
    "Password guessing (R2L – guess_passwd)": dict(
        label="guess_passwd", expected="Attack (hard case)",
        description="Failed telnet login. Looks almost normal in the 41 variables. "
                    "The model misses most of these in KDDTest+.",
        fields=dict(service="telnet", src_bytes=125, dst_bytes=179, logged_in=0,
                    num_failed_logins=1, count=1, srv_count=1, dst_host_count=1,
                    dst_host_srv_count=1, dst_host_same_src_port_rate=1.0,
                    dst_host_srv_diff_host_rate=0.0, dst_host_serror_rate=0.0,
                    dst_host_srv_serror_rate=0.0, dst_host_srv_rerror_rate=0.0)),
}


def scenario_record(name):
    return {**DEFAULT_RECORD, **SCENARIOS[name]["fields"]}