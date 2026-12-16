import 'dart:convert';
import 'package:http/http.dart' as http;

class NetworkLabClient {
  NetworkLabClient({required this.baseUrl, this.token});
  final String baseUrl;
  final String? token;

  Future<Map<String, dynamic>> _post(String path, Object body) async {
    final response = await http.post(
      Uri.parse('$baseUrl$path'),
      headers: {
        'Content-Type': 'application/json',
        if (token != null) 'Authorization': 'Bearer $token',
      },
      body: jsonEncode(body),
    );
    final decoded = jsonDecode(response.body) as Map<String, dynamic>;
    if (response.statusCode >= 400) {
      throw Exception(decoded['error'] ?? 'Network Lab request failed');
    }
    return decoded;
  }

  Future<Map<String, dynamic>> validate(Map<String, dynamic> spec) =>
      _post('/api/validate', {'spec': spec});

  Future<Map<String, dynamic>> analyze(Map<String, dynamic> spec) =>
      _post('/api/analyze', {'spec': spec});

  Future<Map<String, dynamic>> pingMatrix(Map<String, dynamic> spec) =>
      _post('/api/ping-matrix', {'spec': spec});

  Future<Map<String, dynamic>> securityAudit(Map<String, dynamic> spec) =>
      _post('/api/security-audit', {'spec': spec});
}
