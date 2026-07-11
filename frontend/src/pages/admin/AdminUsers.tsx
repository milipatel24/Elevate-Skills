import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import Button from '@/components/ui/Button';
import SearchInput from '@/components/ui/SearchInput';
import Pagination from '@/components/common/Pagination';
import { adminUsersService } from '@/services/adminUsersService';
import { Users, Filter } from 'lucide-react';

interface User {
  user_id: string;
  full_name: string;
  email: string;
  role: string;
  account_status: string;
}

const AdminUsers: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [totalPages, setTotalPages] = useState(1);
  const [searchInput, setSearchInput] = useState('');

  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  const page = parseInt(searchParams.get('page') || '1', 10);
  const search = searchParams.get('search') || '';
  const role = searchParams.get('role') || '';
  const accountStatus = searchParams.get('account_status') || '';

  useEffect(() => {
    setSearchInput(search);
  }, [search]);

  useEffect(() => {
    const fetchUsers = async () => {
      try {
        setLoading(true);
        setError('');
        
        const params: Record<string, any> = { page, limit: 10 };
        if (search) params.search = search;
        if (role) params.role = role;
        if (accountStatus) params.account_status = accountStatus;

        const response = await adminUsersService.getUsers(params);
        const data = response.data.data || response.data;
        
        setUsers(data.users || []);
        setTotalPages(data.pagination?.total_pages || 1);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load users.');
      } finally {
        setLoading(false);
      }
    };
    fetchUsers();
  }, [page, search, role, accountStatus]);

  const updateParams = (updates: Record<string, string>) => {
    const newParams = new URLSearchParams(searchParams);
    Object.entries(updates).forEach(([key, value]) => {
      if (value) {
        newParams.set(key, value);
      } else {
        newParams.delete(key);
      }
    });
    
    // Reset to page 1 on filter change
    if (!updates.page && updates.page !== '') {
        newParams.set('page', '1');
    }
    
    setSearchParams(newParams);
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    updateParams({ search: searchInput });
  };

  const getStatusBadge = (status: string) => {
    switch (status?.toLowerCase()) {
      case 'active':
        return <span className="inline-flex rounded-full bg-green-100 px-2 py-1 text-xs font-semibold text-green-700">Active</span>;
      case 'deactivated':
        return <span className="inline-flex rounded-full bg-red-100 px-2 py-1 text-xs font-semibold text-red-700">Deactivated</span>;
      case 'inactive':
        return <span className="inline-flex rounded-full bg-slate-100 px-2 py-1 text-xs font-semibold text-slate-700">Inactive</span>;
      default:
        return <span className="inline-flex rounded-full bg-slate-100 px-2 py-1 text-xs font-semibold text-slate-700">{status}</span>;
    }
  };

  return (
    <>
      <div className="space-y-6 pb-10">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Manage Users</h2>
            <p className="text-slate-500">View and moderate all users on the platform.</p>
          </div>
        </div>

        {error && (
          <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
            {error}
          </div>
        )}

        {/* Filters and Search */}
        <div className="flex flex-col sm:flex-row gap-4 items-center justify-between bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
          <form onSubmit={handleSearchSubmit} className="w-full sm:w-80">
            <SearchInput 
              placeholder="Search by name or email..." 
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
            />
          </form>

          <div className="flex w-full sm:w-auto items-center gap-3">
            <div className="flex items-center gap-2">
              <Filter className="h-4 w-4 text-slate-400" />
              <select 
                value={role} 
                onChange={(e) => updateParams({ role: e.target.value })}
                className="h-10 rounded-lg border border-slate-200 bg-white px-3 text-sm text-slate-700 outline-none focus:border-blue-500"
              >
                <option value="">All Roles</option>
                <option value="admin">Admin</option>
                <option value="instructor">Instructor</option>
                <option value="student">Student</option>
              </select>
            </div>

            <select 
              value={accountStatus} 
              onChange={(e) => updateParams({ account_status: e.target.value })}
              className="h-10 rounded-lg border border-slate-200 bg-white px-3 text-sm text-slate-700 outline-none focus:border-blue-500"
            >
              <option value="">All Statuses</option>
              <option value="active">Active</option>
              <option value="deactivated">Deactivated</option>
            </select>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden flex flex-col">
          <div className="flex items-center justify-between border-b border-slate-200 p-5 bg-slate-50">
            <div className="flex items-center gap-2 text-slate-800">
              <Users className="h-5 w-5 text-blue-600" />
              <h3 className="text-lg font-bold">All Users</h3>
            </div>
          </div>
          <div className="p-0 overflow-x-auto flex-1">
            <table className="w-full text-left text-sm text-slate-600">
              <thead className="bg-white text-xs uppercase text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="px-6 py-4 font-medium">Name</th>
                  <th className="px-6 py-4 font-medium">Role</th>
                  <th className="px-6 py-4 font-medium">Status</th>
                  <th className="px-6 py-4 font-medium text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 bg-white">
                {loading ? (
                  [1, 2, 3, 4, 5].map(i => (
                    <tr key={i}>
                      <td className="px-6 py-4"><div className="h-4 bg-slate-200 rounded animate-pulse w-48"></div></td>
                      <td className="px-6 py-4"><div className="h-4 bg-slate-200 rounded animate-pulse w-24"></div></td>
                      <td className="px-6 py-4"><div className="h-6 bg-slate-200 rounded-full animate-pulse w-16"></div></td>
                      <td className="px-6 py-4"><div className="h-8 bg-slate-200 rounded animate-pulse w-20 ml-auto"></div></td>
                    </tr>
                  ))
                ) : users.length === 0 ? (
                  <tr>
                    <td colSpan={4} className="px-6 py-12 text-center text-slate-500">No users found matching your filters.</td>
                  </tr>
                ) : (
                  users.map((user) => (
                    <tr key={user.user_id} className="hover:bg-slate-50 transition-colors">
                      <td className="px-6 py-4">
                        <div className="font-medium text-slate-900">{user.full_name}</div>
                        <div className="text-xs text-slate-500 mt-0.5">{user.email}</div>
                      </td>
                      <td className="px-6 py-4 capitalize">{user.role}</td>
                      <td className="px-6 py-4">
                        {getStatusBadge(user.account_status)}
                      </td>
                      <td className="px-6 py-4 text-right">
                        <Button 
                          variant="outlined" 
                          className="!py-1.5 !px-3 text-xs"
                          onClick={() => navigate(`/admin/users/${user.user_id}`)}
                        >
                          Manage
                        </Button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {!loading && users.length > 0 && (
          <Pagination 
            page={page} 
            totalPages={totalPages} 
            onPageChange={(newPage) => updateParams({ page: newPage.toString() })} 
          />
        )}
      </div>
    </>
  );
};

export default AdminUsers;
