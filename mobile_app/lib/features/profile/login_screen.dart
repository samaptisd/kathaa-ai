import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/ai_background.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';
import 'package:kathaa_ai/state/app_state.dart';

class LoginScreen extends ConsumerStatefulWidget {
  const LoginScreen({super.key, this.initialSignUp = false});

  final bool initialSignUp;

  @override
  ConsumerState<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends ConsumerState<LoginScreen> {
  final TextEditingController _nameController = TextEditingController();
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _passwordController = TextEditingController();
  final TextEditingController _confirmController = TextEditingController();
  String _selectedClass = MockData.className;
  String _selectedLanguage = MockData.languages;
  bool _signingUp = false;
  bool _obscurePassword = true;

  @override
  void initState() {
    super.initState();
    _signingUp = widget.initialSignUp;
  }

  @override
  void dispose() {
    _nameController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    _confirmController.dispose();
    super.dispose();
  }

  InputDecoration get _fieldDecoration => InputDecoration(
        filled: true,
        fillColor: AppColors.reading,
        contentPadding:
            const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: AppColors.border),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: AppColors.border),
        ),
      );

  void _showMessage(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }

  void _createAccount() {
    final String name = _nameController.text.trim();
    final String email = _emailController.text.trim();
    final String password = _passwordController.text;
    final String confirm = _confirmController.text;

    if (name.isEmpty) {
      _showMessage('Please enter your name');
      return;
    }
    if (!email.contains('@') || !email.contains('.')) {
      _showMessage('Please enter a valid email');
      return;
    }
    if (password.length < 6) {
      _showMessage('Password must be at least 6 characters');
      return;
    }
    if (password != confirm) {
      _showMessage('Passwords do not match');
      return;
    }

    ref.read(appProvider.notifier).createAccount(
          name: name,
          className: _selectedClass,
          languages: _selectedLanguage,
          email: email,
        );
    context.go('/home');
  }

  @override
  Widget build(BuildContext context) {
    final AppState state = ref.watch(appProvider);

    return ScreenScaffold(
      title: 'Kathaa AI',
      subtitle: 'Every Child’s Personal AI Tutor',
      showBack: false,
      background: const AiPulseBackground(),
      children: [
        const SizedBox(height: 40),
        SurfaceCard(
          child: Column(
            children: [
              Container(
                padding: const EdgeInsets.all(18),
                decoration: BoxDecoration(
                  color: AppColors.indigo,
                  borderRadius: BorderRadius.circular(20),
                ),
                child: const Icon(Icons.auto_stories_rounded,
                    color: Colors.white, size: 40),
              ),
              const SizedBox(height: 20),
              Text(
                _signingUp ? 'Create account' : 'Welcome back',
                style: Theme.of(context).textTheme.headlineMedium,
              ),
              const SizedBox(height: 8),
              Text(
                _signingUp
                    ? 'Set up your personal AI classroom'
                    : 'Continue as ${state.learnerName} · ${state.className}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const SizedBox(height: 24),
              if (_signingUp) ...[
                TextField(
                  controller: _nameController,
                  decoration: _fieldDecoration.copyWith(
                    labelText: 'Your name',
                    hintText: 'e.g. Riya',
                    suffixIcon: _nameController.text.isEmpty
                        ? null
                        : IconButton(
                            onPressed: () {
                              _nameController.clear();
                              setState(() {});
                            },
                            icon: const Icon(Icons.close_rounded),
                            tooltip: 'Clear name',
                          ),
                  ),
                  style: Theme.of(context).textTheme.bodyLarge,
                ),
                const SizedBox(height: 14),
                DropdownButtonFormField<String>(
                  initialValue: _selectedClass,
                  decoration: _fieldDecoration.copyWith(labelText: 'Class'),
                  items: [
                    for (final option in MockData.classes)
                      DropdownMenuItem(value: option, child: Text(option)),
                  ],
                  onChanged: (value) =>
                      setState(() => _selectedClass = value ?? _selectedClass),
                ),
                const SizedBox(height: 14),
                DropdownButtonFormField<String>(
                  initialValue: _selectedLanguage,
                  decoration:
                      _fieldDecoration.copyWith(labelText: 'Languages'),
                  items: [
                    for (final option in MockData.languageOptions)
                      DropdownMenuItem(value: option, child: Text(option)),
                  ],
                  onChanged: (value) => setState(
                    () => _selectedLanguage = value ?? _selectedLanguage,
                  ),
                ),
                const SizedBox(height: 14),
                TextField(
                  controller: _emailController,
                  keyboardType: TextInputType.emailAddress,
                  decoration: _fieldDecoration.copyWith(labelText: 'Email'),
                  style: Theme.of(context).textTheme.bodyLarge,
                ),
                const SizedBox(height: 14),
                TextField(
                  controller: _passwordController,
                  obscureText: _obscurePassword,
                  decoration: _fieldDecoration.copyWith(
                    labelText: 'Password',
                    suffixIcon: IconButton(
                      onPressed: () => setState(
                        () => _obscurePassword = !_obscurePassword,
                      ),
                      icon: Icon(
                        _obscurePassword
                            ? Icons.visibility_outlined
                            : Icons.visibility_off_outlined,
                      ),
                    ),
                  ),
                  style: Theme.of(context).textTheme.bodyLarge,
                ),
                const SizedBox(height: 14),
                TextField(
                  controller: _confirmController,
                  obscureText: _obscurePassword,
                  decoration:
                      _fieldDecoration.copyWith(labelText: 'Confirm password'),
                  style: Theme.of(context).textTheme.bodyLarge,
                ),
                const SizedBox(height: 22),
                PrimaryButton(
                  label: 'Create account',
                  icon: Icons.person_add_rounded,
                  onPressed: _createAccount,
                ),
                const SizedBox(height: 8),
                TextButton(
                  onPressed: () => setState(() => _signingUp = false),
                  child: const Text('Already have an account? Log in'),
                ),
              ] else ...[
                PrimaryButton(
                  label: 'Continue as ${state.learnerName}',
                  icon: Icons.arrow_forward_rounded,
                  onPressed: () {
                    ref.read(appProvider.notifier).login();
                    context.go('/home');
                  },
                ),
                const SizedBox(height: 8),
                TextButton(
                  onPressed: () => setState(() => _signingUp = true),
                  child: const Text('New here? Create account'),
                ),
              ],
            ],
          ),
        ),
      ],
    );
  }
}
