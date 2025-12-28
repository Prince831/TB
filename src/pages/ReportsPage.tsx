import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { FileText, Download, Calendar, Filter } from 'lucide-react';

const predefinedReports = [
  {
    id: 1,
    name: 'Suspicious Activity Report (SAR)',
    description: 'Comprehensive report of flagged suspicious activities',
    frequency: 'Weekly',
    lastGenerated: '2025-10-15',
  },
  {
    id: 2,
    name: 'Daily Transaction Summary',
    description: 'Summary of all transactions processed in the last 24 hours',
    frequency: 'Daily',
    lastGenerated: '2025-10-21',
  },
  {
    id: 3,
    name: 'AML Screening Summary',
    description: 'Anti-money laundering screening results and matches',
    frequency: 'Weekly',
    lastGenerated: '2025-10-14',
  },
  {
    id: 4,
    name: 'Institutional Activity Log',
    description: 'Activity logs for all registered institutions',
    frequency: 'Monthly',
    lastGenerated: '2025-10-01',
  },
  {
    id: 5,
    name: 'KYC Compliance Report',
    description: 'Status of KYC verifications and pending reviews',
    frequency: 'Weekly',
    lastGenerated: '2025-10-14',
  },
  {
    id: 6,
    name: 'High-Risk Entity Report',
    description: 'List of entities with high risk scores and related activities',
    frequency: 'Bi-weekly',
    lastGenerated: '2025-10-07',
  },
];

export function ReportsPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1>Reports Center</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Generate and manage compliance reports
          </p>
        </div>
        <Button className="bg-[#0052CC] hover:bg-[#0052CC]/90">
          <FileText className="h-4 w-4 mr-2" />
          Custom Report Builder
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Predefined Compliance Reports</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {predefinedReports.map((report) => (
              <div
                key={report.id}
                className="flex items-center justify-between p-4 border rounded-lg hover:border-[#0052CC] transition-colors"
              >
                <div className="flex items-start gap-4 flex-1">
                  <div className="p-3 bg-blue-50 dark:bg-blue-900/20 rounded-xl">
                    <FileText className="h-6 w-6 text-blue-500" />
                  </div>
                  <div className="flex-1">
                    <h3 className="mb-1">{report.name}</h3>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      {report.description}
                    </p>
                    <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
                      <span className="flex items-center gap-1">
                        <Calendar className="h-3 w-3" />
                        {report.frequency}
                      </span>
                      <span>Last: {new Date(report.lastGenerated).toLocaleDateString()}</span>
                    </div>
                  </div>
                </div>
                <div className="flex gap-2">
                  <Button variant="outline" size="sm">
                    <Download className="h-4 w-4 mr-2" />
                    Download
                  </Button>
                  <Button size="sm" className="bg-[#0052CC] hover:bg-[#0052CC]/90">
                    Generate
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardContent className="p-6">
            <h3 className="mb-4">Export Options</h3>
            <div className="space-y-2">
              <Button variant="outline" className="w-full justify-start">
                <Download className="h-4 w-4 mr-2" />
                PDF Format
              </Button>
              <Button variant="outline" className="w-full justify-start">
                <Download className="h-4 w-4 mr-2" />
                Excel (XLSX)
              </Button>
              <Button variant="outline" className="w-full justify-start">
                <Download className="h-4 w-4 mr-2" />
                CSV Format
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <h3 className="mb-4">Scheduled Reports</h3>
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
              Automate report generation and delivery
            </p>
            <Button className="w-full bg-[#0052CC] hover:bg-[#0052CC]/90">
              <Calendar className="h-4 w-4 mr-2" />
              Configure Schedule
            </Button>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <h3 className="mb-4">Report History</h3>
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
              Access previously generated reports
            </p>
            <Button variant="outline" className="w-full">
              <FileText className="h-4 w-4 mr-2" />
              View Archive
            </Button>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
