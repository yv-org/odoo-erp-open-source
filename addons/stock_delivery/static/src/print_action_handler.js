import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";
import { download } from "@web/core/network/download";

async function print(ip, job) {
    const printMethod = job.type === "epos"
        ? ePosPrint
        : job.type === "zpl"
            ? zplPrint
            : downloadAttachment;
    return printMethod(ip, job.report);
}

async function downloadAttachment(_ip, report) {
    await download({
        data: {},
        url: report,
    })
    return { result: true };
}

async function zplPrint(ip, report) {
    const params = {
        method: "POST",
        body: report,
        signal: AbortSignal.timeout(15000),
        headers: {
            "Content-Length": report.length,
            "Content-Type": "text/plain; charset=utf-8",
        },
    };

    try {
        const res = await fetch(`http://${ip}/pstprnt`, params);
        return {
            result: res.ok,
            errorCode: res.ok ? null : res.statusText,
        };
    } catch {
        return { result: false };
    }
}

async function ePosPrint(ip, report) {
    const params = {
        method: "POST",
        body: report,
        signal: AbortSignal.timeout(15000),
    };

    try {
        const res = await fetch(`http://${ip}/cgi-bin/epos/service.cgi?devid=local_printer`, params);
        const body = await res.text();
        const parser = new DOMParser();
        const parsedBody = parser.parseFromString(body, "application/xml");
        const response = parsedBody.querySelector("response");
        return {
            result: response.getAttribute("success") === "true",
            errorCode: response.getAttribute("code"),
        };
    } catch {
        return { result: false };
    }
}

async function printActionHandler(action, options, env) {
    const orm = env.services.orm;
    if (!action.printer_ip) {
        return false;
    }
    const jobs = await orm.call("ir.actions.report", "get_print_jobs", [
        action.report_id,
        action.context.active_ids,
        action.data,
    ]);

    // print jobs one by one and retry if the printers is waiting for the user to eject the paper
    while (jobs.length > 0) {
        const res = await print(action.printer_ip, jobs.at(-1));

        if (res.result) {
            jobs.pop();
            continue;
        }

        if (res.errorCode === "ERROR_WAIT_EJECT") {
            await new Promise(r => setTimeout(r, 1000));
            continue;
        }

        env.services.notification.add(_t(
            "Error occurred while printing the document. Please check the printer and try again: %s",
                res.errorCode
            ), {
                type: "danger",
            },
        );
        jobs.pop();
    }
    options.onClose?.();
    return true;
}

registry
    .category("ir.actions.report handlers")
    .add("print_action_andler", printActionHandler);
