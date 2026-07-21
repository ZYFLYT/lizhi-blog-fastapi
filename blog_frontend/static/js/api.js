// API 服务文件
// 统一封装所有 API 调用和 Token 管理

const API_BASE = 'http://127.0.0.1:8000/api';

// Token 管理
const TokenManager = {
    // 获取 Token
    getToken() {
        return localStorage.getItem('token');
    },
    
    // 设置 Token
    setToken(token) {
        localStorage.setItem('token', token);
    },
    
    // 删除 Token
    removeToken() {
        localStorage.removeItem('token');
    },
    
    // 检查 Token 是否存在
    hasToken() {
        return !!localStorage.getItem('token');
    }
};

// 用户信息管理
const UserManager = {
    // 获取用户信息
    getUserInfo() {
        const userInfo = localStorage.getItem('userInfo');
        return userInfo ? JSON.parse(userInfo) : null;
    },
    
    // 设置用户信息
    setUserInfo(userInfo) {
        localStorage.setItem('userInfo', JSON.stringify(userInfo));
    },
    
    // 删除用户信息
    removeUserInfo() {
        localStorage.removeItem('userInfo');
    },
    
    // 获取用户 ID
    getUserId() {
        const userInfo = this.getUserInfo();
        return userInfo ? userInfo.id : null;
    }
};

// 创建 Axios 实例
const axiosInstance = axios.create({
    baseURL: API_BASE,
    timeout: 10000,
    headers: {
        'Content-Type': 'application/json'
    }
});

// 请求拦截器，添加 Token
axiosInstance.interceptors.request.use(
    config => {
        const token = TokenManager.getToken();
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        }
        return config;
    },
    error => {
        return Promise.reject(error);
    }
);

// 响应拦截器，处理错误
axiosInstance.interceptors.response.use(
    response => {
        return response;
    },
    error => {
        // 处理 401 错误（Token 过期或无效）
        if (error.response && error.response.status === 401) {
            TokenManager.removeToken();
            UserManager.removeUserInfo();
            alert('登录已过期，请重新登录');
            window.location.href = 'login.html';
        }
        return Promise.reject(error);
    }
);

// API 调用封装
const API = {
    // 用户相关 API
    user: {
        // 注册
        register(data) {
            return axiosInstance.post('/user/register', data);
        },
        
        // 登录
        login(data) {
            return axiosInstance.post('/user/login', data);
        },
        
        // 获取用户信息
        getUserInfo(userId) {
            return axiosInstance.get(`/user/info/${userId}`);
        },
        
        // 更新头像
        updateAvatar(formData) {
            return axiosInstance.post('/user/update_avatar', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            });
        }
    },
    
    // 文章相关 API
    article: {
        // 获取文章列表
        getList(params) {
            return axiosInstance.get('/article/list', { params });
        },
        
        // 获取文章详情
        getInfo(articleId) {
            return axiosInstance.get(`/article/info/${articleId}`);
        },
        
        // 创建文章
        create(data) {
            return axiosInstance.post('/article/create', data);
        },
        
        // 更新文章
        update(articleId, data) {
            return axiosInstance.put(`/article/update/${articleId}`, data);
        },
        
        // 删除文章
        delete(articleId) {
            return axiosInstance.delete(`/article/delete/${articleId}`);
        },
        
        // 获取我的文章
        getMyArticles(params) {
            return axiosInstance.get('/article/my', { params });
        },
        
        // 获取用户文章
        getUserArticles(userId, params) {
            return axiosInstance.get(`/article/user/${userId}`, { params });
        }
    }
};

// 工具函数
const Utils = {
    // 格式化日期
    formatDate(dateStr) {
        if (!dateStr) return '未知日期';
        try {
            const date = new Date(dateStr);
            return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
        } catch (e) {
            return dateStr;
        }
    },
    
    // 检查是否是当前用户的文章
    isCurrentUserArticle(articleUserId) {
        return UserManager.getUserId() === articleUserId;
    }
};

// 导出
try {
    window.TokenManager = TokenManager;
    window.UserManager = UserManager;
    window.API = API;
    window.Utils = Utils;
} catch (e) {
    // 非浏览器环境不导出
    console.log('Not in browser environment');
}